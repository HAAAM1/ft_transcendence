import { motion } from "motion/react";
import useItemEntrance from "../../../hooks/useItemEntrance";
import { TrashIcon } from "@phosphor-icons/react";
import { useTranslation } from "react-i18next";
import type { MessageRead } from "../../../client";

interface MessageProps {
  message: MessageRead;
  mine: boolean;
  onDelete?: () => void;
  isDeleting?: boolean;
}

function Message({ message, mine, onDelete, isDeleting = false }: MessageProps)
{
  const { t } = useTranslation("chat");
  const entrance = useItemEntrance();

  if (!mine)
  {
    return (
      <motion.div {...entrance} className="max-w-[75%] sm:max-w-[55%] card border-none my-1 py-2 self-start">
        <p dir="auto" className="whitespace-pre-wrap wrap-anywhere">{message.content}</p>
      </motion.div>
    );
  }

  return (
    <motion.div {...entrance} className="group flex items-center gap-1.5 self-end max-w-[75%] sm:max-w-[55%] my-1">
      {onDelete && (
        <button
          type="button"
          onClick={onDelete}
          disabled={isDeleting}
          aria-label={t("delete_message")}
          title={t("delete_message")}
          className="pill p-1.5 shrink-0 text-ink-gray hover:text-ink-red dark:text-ink-slate dark:hover:text-red-400 opacity-70 sm:opacity-0 sm:group-hover:opacity-100 focus-visible:opacity-100 disabled:opacity-40"
        >
          <TrashIcon size={16} />
        </button>
      )}
      <div className="min-w-0 card border-none py-2 bg-primary text-ink-white">
        <p dir="auto" className="whitespace-pre-wrap wrap-anywhere">{message.content}</p>
      </div>
    </motion.div>
  );
}

export default Message;
