import { motion } from "motion/react";
import useItemEntrance from "../../../hooks/useItemEntrance";
import type { ConversationRead } from "../../../client";
import Avatar from "../../../components/ui/Avatar";
import { useLayoutContext } from "../../../hooks/useLayoutContext";
import { NavLink } from "react-router";

function ChatItem({ chat, unreadCount }: { chat: ConversationRead; unreadCount: number })
{
  const { onlineById } = useLayoutContext();
  const entrance = useItemEntrance();
  return (
    <motion.li {...entrance}>
      <NavLink to={`/chat/conversation/${chat.id}`}
        className="flex items-center gap-3 p-2 m-2 pill rounded-xl aria-[current=page]:bg-primary/10">
        <Avatar size={48} src={chat.profile.avatar_url ?? undefined} online={onlineById[chat.profile.account_id]} />
        <p className="truncate h5 flex-1">{chat.profile.display_name}</p>
        {unreadCount > 0 && <span className="rounded-full bg-primary px-2 py-0.5 text-xs font-bold text-white">{unreadCount > 99 ? "99+" : unreadCount}</span>}
      </NavLink>
    </motion.li>
  );
}

export default ChatItem;
