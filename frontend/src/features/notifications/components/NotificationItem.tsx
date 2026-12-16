import { BellIcon as Bell } from "@phosphor-icons/react";
import Avatar from "../../../components/ui/Avatar";
import { useTranslation } from "react-i18next";

interface NotificationItemProps {
    accountName: string;
    timeAgo: string;
}

export default function NotificationItem({ accountName, timeAgo }: NotificationItemProps) {
    const { t } = useTranslation("notifications")
    return (
        <li tabIndex={0} className="flex gap-2 card border-0 py-2 px-5 rounded-none border-b border-inherit dark:border-inherit">
            <div className="self-center rounded-full p-2 translate-y-[-25%]">
                <Bell weight="fill" size={25} className="text-primary" />
            </div>
            <div className="flex flex-col w-full min-w-0">
                <div className="mb-2">
                    <Avatar />
                </div>
                <div className="flex" dir="auto">
                    <span className="shrink-0 whitespace-pre">{t("text")}</span>
                    <div className="flex min-w-0 flex-1">
                        <a href="#" className="truncate">{accountName}</a>
                        <span className="text-ink-gray dark:text-ink-slate shrink-0 whitespace-pre"> . {timeAgo}</span>
                    </div>
                </div>
            </div>
        </li>
    );
}
