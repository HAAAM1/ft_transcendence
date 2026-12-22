import type { ConversationRead } from "../../../client";
import Avatar from "../../../components/ui/Avatar";
import { NavLink } from "react-router";

function ChatItem({ chat }: { chat: ConversationRead })
{
  return (
    <li>
      <NavLink to={`/chat/conversation/${chat.id}`}
        className="flex items-center gap-3 p-2 m-2 pill rounded-xl aria-[current=page]:bg-primary/10">
        <Avatar size={48} src={chat.profile.avatar_url ?? undefined} />
        <p className="truncate h5">{chat.profile.display_name}</p>
      </NavLink>
    </li>
  );
}

export default ChatItem;
