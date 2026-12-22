import { BellIcon, EyeIcon } from "@phosphor-icons/react";
import { Link } from "react-router";
import { useTranslation } from "react-i18next";
import type { NotificationRead } from "../../../client";

interface NotificationItemProps {
  item: NotificationRead;
  onRead: () => void;
}

export default function NotificationItem({ item, onRead }: NotificationItemProps)
{
  const { t, i18n } = useTranslation("notifications");
  const isVisit = item.type === "profile_visit";
  const Icon = isVisit ? EyeIcon : BellIcon;
  const hasActor = isVisit || item.type === "friend_request" || item.type === "friend_accepted";
  const message = hasActor ? t(item.type, { name: item.title }) : item.title + " " + item.message;
  // PostgreSQL stores these UTC timestamps without the timezone suffix.
  const timestamp = item.creation_date;
  const hasTimezone = /Z$|[+-]\d{2}:\d{2}$/.test(timestamp);
  const date = new Date(hasTimezone ? timestamp : timestamp + "Z");

  return (
    <li className="flex items-center gap-3 px-4 py-3 border-b border-inherit">
      <Icon size={24} weight={item.is_read ? "regular" : "fill"} className="shrink-0 text-primary" />
      <div className="min-w-0 flex-1 break-words">
        {item.actor_id ? (
          <Link to={`/profile/${item.actor_id}`} onClick={item.is_read ? undefined : onRead}
            className="block hover:underline">
            {message}
          </Link>
        ) : <p>{message}</p>}
        <time dateTime={item.creation_date} className="text-xs text-ink-gray dark:text-ink-slate">
          {date.toLocaleString(i18n.language, { dateStyle: "medium", timeStyle: "short" })}
        </time>
      </div>
      {!item.is_read && (
        <button type="button" className="pill text-sm font-bold text-primary-text dark:text-primary" onClick={onRead}>
          {t("read")}
        </button>
      )}
    </li>
  );
}
