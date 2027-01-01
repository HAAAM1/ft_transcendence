import { motion } from "motion/react";
import useItemEntrance from "../../../hooks/useItemEntrance";
import {
  BellIcon,
  BookmarkSimpleIcon,
  ChatCircleIcon,
  HeartIcon,
  KeyIcon,
  ShieldCheckIcon,
  TrashIcon,
  UserCircleIcon,
} from "@phosphor-icons/react";
import { Link } from "react-router";
import { useTranslation } from "react-i18next";
import type { NotificationRead } from "../../../client";
import PostTime from "../../posts/components/PostTime";

interface NotificationItemProps {
  item: NotificationRead;
  onRead: () => void;
}

function NotificationIcon({ type, read }: { type: string; read: boolean })
{
  const props = { size: 24, weight: read ? "regular" as const : "fill" as const, className: "shrink-0 text-primary" };
  if (type.endsWith("_deleted"))
  {
    return <TrashIcon {...props} />;
  }
  if (type === "like" || type === "like_created")
  {
    return <HeartIcon {...props} />;
  }
  if (type === "comment" || type === "comment_created" || type === "message")
  {
    return <ChatCircleIcon {...props} />;
  }
  if (type === "bookmark_created")
  {
    return <BookmarkSimpleIcon {...props} />;
  }
  if (type === "api_key_created")
  {
    return <KeyIcon {...props} />;
  }
  if (type === "session_created" || type === "password_updated")
  {
    return <ShieldCheckIcon {...props} />;
  }
  if (type.startsWith("profile_") || type.startsWith("avatar_") || type.startsWith("account_"))
  {
    return <UserCircleIcon {...props} />;
  }
  return <BellIcon {...props} />;
}

function notificationTarget(item: NotificationRead): string | null
{
  if (item.conversation_id)
  {
    return `/chat/conversation/${item.conversation_id}`;
  }
  if (item.target_id)
  {
    return `/post/${item.target_id}`;
  }
  if (item.type === "api_key_created" || item.type === "api_key_deleted")
  {
    return "/settings/apis";
  }
  if (item.type === "session_created" || item.type === "session_deleted")
  {
    return "/settings/sessions";
  }
  if (item.type === "account_updated" || item.type === "password_updated")
  {
    return "/settings";
  }
  if (item.type === "profile_updated" || item.type === "avatar_updated")
  {
    return item.actor_id ? `/profile/${item.actor_id}` : "/profile";
  }
  if (item.actor_id && !item.type.endsWith("_deleted"))
  {
    return `/profile/${item.actor_id}`;
  }
  return null;
}

export default function NotificationItem({ item, onRead }: NotificationItemProps)
{
  const { t } = useTranslation("notifications");
  const entrance = useItemEntrance();
  const message = t(item.type, {
    name: item.title,
    defaultValue: `${item.title} ${item.message}`,
  });
  const target = notificationTarget(item);
  return (
    <motion.li {...entrance} className="flex items-center gap-3 px-4 py-3 border-b border-inherit">
      <NotificationIcon type={item.type} read={item.is_read} />
      <div className="min-w-0 flex-1 break-words">
        {target ? (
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
    </motion.li>
  );
}
