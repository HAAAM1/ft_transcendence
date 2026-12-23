import type { MessageRead } from "../../../client";

function Message({ message, mine }: { message: MessageRead; mine: boolean })
{
  const style = mine ? "bg-primary text-ink-white self-end" : "self-start";
  return (
    <div className={`max-w-[75%] sm:max-w-[55%] card border-none my-1 py-2 ${style}`}>
      <p dir="auto" className="whitespace-pre-wrap wrap-anywhere">{message.content}</p>
    </div>
  );
}

export default Message;
