import { useTranslation } from "react-i18next";
import TimeAgo from "react-timeago";

function formatPostTime(timestamp: number, locale: string) {
    const now = new Date();
    const seconds = Math.max(0, Math.floor((now.getTime() - timestamp) / 1000));

    if (seconds < 86400) {
        const unit = seconds < 60 ? "second" : seconds < 3600 ? "minute" : "hour";
        const divisor = { second: 1, minute: 60, hour: 3600 }[unit];
        return new Intl.NumberFormat(locale, {
            style: "unit",
            unit,
            unitDisplay: "narrow",
        }).format(Math.floor(seconds / divisor));
    }

    const date = new Date(timestamp);
    return date.toLocaleDateString(locale, {
        month: "short",
        day: "numeric",
        year: date.getFullYear() === now.getFullYear() ? undefined : "numeric",
    });
}

export default function PostTime({ date }: { date: string }) {
    const { i18n } = useTranslation();
    const locale = i18n.language;

    return (
        <span className="text-ink-gray dark:text-ink-slate whitespace-nowrap">
            <span className="whitespace-pre"> . </span>
            <TimeAgo
                date={date}
                minPeriod={60}
                formatter={(_value, _unit, _suffix, timestamp) => formatPostTime(timestamp, locale)}
                title={new Date(date).toLocaleString(locale)}
            />
        </span>
    );
}
