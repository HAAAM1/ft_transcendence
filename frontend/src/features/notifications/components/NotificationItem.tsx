import { BellIcon, ChatCircleIcon, EyeIcon, HeartIcon } from "@phosphor-icons/react";
import { Link } from "react-router";
import { useTranslation } from "react-i18next";
import type { NotificationRead } from "../../../client";
import PostTime from "../../posts/components/PostTime";

interface NotificationItemProps {
  item: NotificationRead;
  onRead: () => void;
}

export default function NotificationItem({ item, onRead }: NotificationItemProps)
{
  const { t } = useTranslation("notifications");
  const isVisit = item.type === "profile_visit";
  const Icon = isVisit ? EyeIcon : item.type === "like" ? HeartIcon : item.type === "comment" || item.type === "message" ? ChatCircleIcon : BellIcon;
  const hasActor = isVisit || item.type === "friend_request" || item.type === "friend_accepted" || item.type === "like" || item.type === "comment" || item.type === "message";
  const message = hasActor ? t(item.type, { name: item.title }) : item.title + " " + item.message;
  const target = item.conversation_id
    ? `/chat/conversation/${item.conversation_id}`
    : item.target_id ? `/post/${item.target_id}` : `/profile/${item.actor_id}`;
  return (
    <li className="flex items-center gap-3 px-4 py-3 border-b border-inherit">
      <Icon size={24} weight={item.is_read ? "regular" : "fill"} className="shrink-0 text-primary" />
      <div className="min-w-0 flex-1 break-words">
        {item.actor_id ? (
          <Link to={target} onClick={item.is_read ? undefined : onRead}
            className="block hover:underline">
            {message}
          </Link>
        ) : <p>{message}</p>}
        <span className="text-xs"><PostTime date={item.creation_date} /></span>
      </div>
      {!item.is_read && (
        <button type="button" className="pill text-sm font-bold text-primary-text dark:text-primary" onClick={onRead}>
          {t("read")}
        </button>
      )}
    </li>
  );
}
