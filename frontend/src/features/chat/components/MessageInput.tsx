import { useTranslation } from "react-i18next";
import { ArrowUpIcon } from "@phosphor-icons/react";
import { useState, type SubmitEvent } from "react";
import { useNavigate } from "react-router";
import { useSendMessage } from "../../../hooks/messages";

interface MessageInputProps {
  recipientId: number;
  conversationId?: number;
}

function MessageInput({ recipientId, conversationId }: MessageInputProps)
{
  const [text, setText] = useState("");
  const { t } = useTranslation(["message_input", "chat"]);
  const send = useSendMessage();
  const navigate = useNavigate();

  function handleSubmit(event: SubmitEvent<HTMLFormElement>)
  {
    event.preventDefault();
    const content = text.trim();
    if (!content || send.isPending)
    {
      return;
    }

    send.mutate({ recipient_id: recipientId, content }, {
      onSuccess: message =>
      {
        setText("");
        if (!conversationId)
        {
          navigate(`/chat/conversation/${message.conversation_id}`, { replace: true });
        }
      },
    });
  }

  return (
    <footer className="w-full p-4 bg-light-bg dark:bg-dark-bg">
      <form onSubmit={handleSubmit} className="w-full flex px-4 py-2 border border-rule-light dark:border-rule-dim rounded-3xl">
        <textarea placeholder={t("placeholder")} value={text} onChange={event =>
        {
          if (send.error)
          {
            send.reset();
          } setText(event.target.value);
        }}
        disabled={send.isPending} rows={1} dir="auto"
        className="self-center field-sizing-content resize-none max-h-60 w-full min-w-0 focus:outline-none placeholder-ink-gray dark:placeholder-ink-slate" />
        <button type="submit" disabled={!text.trim() || send.isPending} aria-label={t("chat:send")}
          className="btn rounded-full ms-2 p-2 self-end disabled:opacity-50">
          <ArrowUpIcon weight="bold" size={19} />
        </button>
      </form>
      {send.error && <p className="err-msg" role="alert">{t("send_error")}</p>}
    </footer>
  );
}

export default MessageInput;
