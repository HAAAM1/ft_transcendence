import { CaretRightIcon } from "@phosphor-icons/react";
import { motion } from "motion/react";
import { useEffect } from "react";
import { useTranslation } from "react-i18next";
import { Link } from "react-router";
import Avatar from "../../../components/ui/Avatar";
import { useGetFriends } from "../../../hooks/friends";
import useItemEntrance from "../../../hooks/useItemEntrance";

interface OnlineFriendsProps {
  accountId: number;
  onlineById: Record<number, boolean | null>;
}

export default function OnlineFriends({ accountId, onlineById }: OnlineFriendsProps)
{
  const { t } = useTranslation("friend");
  const entrance = useItemEntrance();
  const count = Object.entries(onlineById).filter(([id, status]) => status && Number(id) !== accountId).length;
  const { data, hasNextPage, fetchNextPage, isFetching, isError, refetch } = useGetFriends(count > 0);
  const online = data?.filter(({ profile }) => onlineById[profile.account_id]) ?? [];
  const needsMore = online.length < count && hasNextPage;

  useEffect(() =>
  {
    if (needsMore && !isFetching && !isError)
    {
      void fetchNextPage();
    }
  }, [needsMore, data, isFetching, isError, fetchNextPage]);

  return (
    <section className="card mt-2 flex min-h-0 flex-col p-0 overflow-hidden">
      <header className="flex items-center justify-between gap-2 px-4 pt-4 pb-2">
        <h2 className="h4">{t("online_title")}</h2>
        <span className="rounded-full bg-ink-green/10 px-2 text-sm font-semibold text-green-800 dark:text-green-300">{count}</span>
      </header>
      <ul className="overflow-y-auto overscroll-contain px-2">
        {online.map(({ profile }) => (
          <motion.li key={profile.account_id} {...entrance}>
            <Link to={`/profile/${profile.account_id}`} className="pill rounded-xl flex items-center gap-3 p-2">
              <Avatar size={36} src={profile.avatar_url ?? undefined} online />
              <span className="h5 flex-1 truncate">{profile.display_name}</span>
              <CaretRightIcon size={14} className="rtl:rotate-180 text-ink-gray dark:text-ink-slate" />
            </Link>
          </motion.li>
        ))}
      </ul>
      {isError && count > 0 ? (
        <p role="alert" className="px-4 py-2 text-sm">
          {t("error")} <button className="link cursor-pointer" onClick={() => refetch()}>{t("retry")}</button>
        </p>
      ) : online.length === 0 && (
        <p role="status" className="px-4 py-2 text-sm text-ink-gray dark:text-ink-slate">
          {onlineById[accountId] == null || isFetching || needsMore ? t("loading") : t("online_empty")}
        </p>
      )}
      <Link to="/friends" className="m-4 mt-3 self-start text-sm font-semibold text-primary-text dark:text-primary hover:underline">
        {t("title")}
      </Link>
    </section>
  );
}
