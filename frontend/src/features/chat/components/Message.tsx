import type { MessageRead } from "../../../client";
import { client } from "../../../client/client.gen";
import { useTranslation } from "react-i18next";

function Message({ message, mine }: { message: MessageRead; mine: boolean })
{
  const { t } = useTranslation("message_input");
  const style = mine ? "bg-primary text-ink-white self-end" : "self-start";
  return (
    <div className={`max-w-[75%] sm:max-w-[55%] card border-none my-1 py-2 ${style}`}>
      {message.audio_url ? (
        <audio controls preload="none" aria-label={t("voice")} className="max-w-full"
          src={`${client.getConfig().baseUrl ?? ""}${message.audio_url}`} />
      ) : (
        <p dir="auto" className="whitespace-pre-wrap wrap-anywhere">{message.content}</p>
      )}
    </div>
  );
}

export default Message;
