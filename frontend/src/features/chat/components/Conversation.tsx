import { useEffect, useState } from "react";
import { Navigate, useMatch, useRouteLoaderData, useSearchParams } from "react-router";
import { useTranslation } from "react-i18next";
import type { ProfileRead } from "../../../client";
import { useGetConversation } from "../../../hooks/conversations";
import { useGetMessages } from "../../../hooks/messages";
import { useMarkChatRead } from "../../../hooks/notifications";
import { useGetProfile } from "../../../hooks/profile";
import VoicePlayer from "./VoicePlayer";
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
  else if (!validId || chat.isError)
  {
    content = <p className="m-auto" role="alert">{t("error")}</p>;
  }
  else if (chat.isPending)
  {
    content = <p className="m-auto" role="status">{t("loading")}</p>;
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
  const profile = useGetProfile(recipient);
  if (profile.isPending)
  {
    return <p role="status" className="m-auto">{t("loading")}</p>;
  }
  if (profile.isError)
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
  const { t } = useTranslation("chat");
  const messages = useGetMessages(conversationId);
  const markChatRead = useMarkChatRead();
  const [clips, setClips] = useState<Blob[]>([]);
  useEffect(() => {
    if (conversationId && messages.data) {
      markChatRead.mutate(conversationId);
    }
  }, [conversationId, messages.data, markChatRead.mutate]);
  return (
    <>
      <ChatHeader profile={profile} />
      <div className="flex flex-col-reverse overflow-y-auto flex-1">
        <div className="flex flex-col p-4">
          {messages.isLoading && <p role="status">{t("loading")}</p>}
          {messages.isError && <p role="alert">{t("error")}</p>}
          {(messages.hasNextPage || messages.isError) && (
            <button className="pill mx-auto" disabled={messages.isFetching}
              onClick={() => messages.isError && !messages.isFetchNextPageError ? messages.refetch() : messages.fetchNextPage()}>
              {messages.isError ? t("retry") : t("older")}
            </button>
          )}
          {messages.data?.map(message => (
            <Message key={message.id} message={message} mine={message.sender_id !== profile.account_id} />
          ))}
          {clips.map((clip, index) => (
            <div key={index} className="self-end my-2 w-80 max-w-[85%] sm:max-w-[55%] min-w-0">
              <VoicePlayer clip={clip} />
            </div>
          ))}
        </div>
      </div>
      <MessageInput recipientId={profile.account_id} conversationId={conversationId}
        onAdd={clip => setClips(previous => [...previous, clip])} />
    </>
  );
}

export default Conversation;
