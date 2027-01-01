import { useEffect, useRef } from "react";
import { Navigate, useMatch, useRouteLoaderData, useSearchParams } from "react-router";
import { useTranslation } from "react-i18next";
import type { ProfileRead } from "../../../client";
import { useGetConversation } from "../../../hooks/conversations";
import { useGetMessages, useDeleteMessage } from "../../../hooks/messages";
import { useMarkChatRead } from "../../../hooks/notifications";
import { useGetProfile } from "../../../hooks/profile";
import ChatHeader from "./ChatHeader";
import Message from "./Message";
import MessageInput from "./MessageInput";

function Conversation()
{
  const { t } = useTranslation("chat");
  const id = useMatch("/chat/conversation/:id")?.params.id;
  const [params] = useSearchParams();
  const recipient = Number(params.get("to"));
  const accountId = useRouteLoaderData<number>("layouts/AppLayout");
  const conversationId = Number(id);
  const validId = Number.isSafeInteger(conversationId) && conversationId > 0;
  const chat = useGetConversation(validId ? conversationId : undefined);

  let content;
  if (!id)
  {
    content = <p className="m-auto">{t("select")}</p>;
  }
  else if (id === "new" && Number.isSafeInteger(recipient) && recipient > 0 && recipient !== accountId)
  {
    content = <NewConversation key={recipient} recipient={recipient} />;
  }
  else if (!validId || chat.isError || (!chat.isPending && !chat.data?.profile))
  {
    content = <p className="m-auto" role="alert">{t("error")}</p>;
  }
  else if (chat.isPending)
  {
    content = <span role="status" className="sr-only">{t("loading")}</span>;
  }
  else
  {
    content = <Thread key={chat.data.id} profile={chat.data.profile} conversationId={chat.data.id} />;
  }

  return (
    <section className="flex flex-col h-full min-w-0 w-full border-x border-rule-light dark:border-rule-dim max-w-full sm:w-150 2md:w-130 xl:w-200">
      {content}
    </section>
  );
}

function NewConversation({ recipient }: { recipient: number })
{
  const { t } = useTranslation("chat");
  const profile = useGetProfile(recipient, 3000);
  if (profile.isPending)
  {
    return <span role="status" className="sr-only">{t("loading")}</span>;
  }
  if (profile.isError || !profile.data?.data)
  {
    return <p role="alert" className="m-auto">{t("error")}</p>;
  }

  const person = profile.data.data;
  if (person.conversation_id)
  {
    return <Navigate replace to={`/chat/conversation/${person.conversation_id}`} />;
  }
  return <Thread profile={person} />;
}

function Thread({ profile, conversationId }: { profile: ProfileRead; conversationId?: number })
{
  const { t } = useTranslation(["chat", "delete_account"]);
  const dialog = useRef<HTMLDialogElement>(null);
  const selectedId = useRef<number | null>(null);
  const messages = useGetMessages(conversationId);
  const deleteMessage = useDeleteMessage(conversationId ?? 0);
  const { mutate: markChatRead } = useMarkChatRead();
  const messageCount = messages.data?.length ?? 0;
  const latestMessageId = messages.data?.at(-1)?.id;
  useEffect(() =>
  {
    if (conversationId && messageCount > 0)
    {
      markChatRead(conversationId);
    }
  }, [conversationId, messageCount, latestMessageId, markChatRead]);
  return (
    <>
      <ChatHeader profile={profile} />
      <div className="flex flex-col-reverse overflow-y-auto flex-1">
        <div className="flex flex-col p-4">
          {messages.isLoading && <span role="status" className="sr-only">{t("loading")}</span>}
          {messages.isError && <p role="alert">{t("error")}</p>}
          {(messages.hasNextPage || messages.isError) && (
            <button className="pill mx-auto" disabled={messages.isFetching}
              onClick={() => messages.isError && !messages.isFetchNextPageError ? messages.refetch() : messages.fetchNextPage()}>
              {messages.isError ? t("retry") : t("older")}
            </button>
          )}
          {messages.data?.map(message =>
          {
            const mine = message.sender_id !== profile.account_id;
            return (
              <Message
                key={message.id}
                message={message}
                mine={mine}
                onDelete={mine ? () =>
                {
                  selectedId.current = message.id;
                  dialog.current?.showModal();
                } : undefined}
                isDeleting={deleteMessage.isPending && deleteMessage.variables === message.id}
              />
            );
          })}
        </div>
      </div>
      <MessageInput recipientId={profile.account_id} conversationId={conversationId} />
      <dialog
        ref={dialog}
        aria-labelledby="delete-message-title"
        aria-describedby="delete-message-warning"
        className="card m-auto w-[calc(100%-2rem)] max-w-sm p-6 text-ink-black shadow-xl backdrop:bg-overlay dark:text-ink-white"
        onClose={() =>
        {
          selectedId.current = null;
        }}
      >
        <h2 id="delete-message-title" className="h3 mb-2">{t("delete_message")}</h2>
        <p id="delete-message-warning" className="text-ink-gray dark:text-ink-slate">{t("confirm_delete_message")}</p>
        <div className="mt-5 flex flex-wrap justify-end gap-2 border-inherit">
          <button
            type="button"
            className="pill flex-1 border-2 border-inherit font-bold sm:flex-none"
            onClick={() => dialog.current?.close()}
          >
            {t("delete_account:cancel")}
          </button>
          <button
            type="button"
            className="btn flex-1 border-ink-red bg-ink-red py-2 text-ink-white disabled:opacity-50 sm:flex-none"
            disabled={deleteMessage.isPending}
            onClick={() =>
            {
              const messageId = selectedId.current;
              if (messageId === null || deleteMessage.isPending)
              {
                return;
              }
              dialog.current?.close();
              deleteMessage.mutate(messageId);
            }}
          >
            {t("delete_account:confirm")}
          </button>
        </div>
      </dialog>
    </>
  );
}

export default Conversation;
