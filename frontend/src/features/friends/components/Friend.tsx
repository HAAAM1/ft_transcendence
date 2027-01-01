import { motion } from "motion/react";
import useItemEntrance from "../../../hooks/useItemEntrance";
import ListSkeleton from "../../../components/ui/ListSkeleton";
import { CaretRightIcon } from "@phosphor-icons/react";
import { useTranslation } from "react-i18next";
import { Link } from "react-router";
import Avatar from "../../../components/ui/Avatar";
import { useSearchFriendRequests } from "../../../hooks/friends";
import { useLayoutContext } from "../../../hooks/useLayoutContext";
import type { FriendSearchProps } from "../types";

function Friend({ search, sort }: FriendSearchProps)
{
  const { t } = useTranslation("friend");
  const entrance = useItemEntrance();
  const { onlineById } = useLayoutContext();
  const {
    data: friends,
    isPending,
    isError,
    isFetching,
    isFetchNextPageError,
    hasNextPage,
    fetchNextPage,
    refetch,
  } = useSearchFriendRequests(search, "accepted", sort);

  if (isPending)
  {
    return <ListSkeleton variant="friends" label={t("loading")} />;
  }

  return (
    <section className="p-4 border-inherit">
      {friends?.length === 0 && !isError && (
        <p className="py-4 text-center">{search.trim() ? t("friends:no_results") : t("empty")}</p>
      )}
      <ul className="grid sm:grid-cols-2 border-inherit gap-2 py-4">
        {friends?.map(({ id, profile }) => (
          <motion.li {...entrance} key={id} className="border-inherit min-w-0">
            <Link to={`/profile/${profile.account_id}`} className="flex items-center gap-3 p-3 pill rounded-xl border border-inherit">
              <Avatar size={48} src={profile.avatar_url ?? undefined} online={onlineById[profile.account_id]} />
              <h4 className="h4 min-w-0 flex-1 truncate">{profile.display_name}</h4>
              <CaretRightIcon weight="bold" size={12} className="rtl:rotate-180" />
            </Link>
          </motion.li>
        ))}
      </ul>
      {isError && <p role="alert" className="text-center">{t("error")}</p>}
      {(isError || hasNextPage) && (
        <button
          type="button"
          className="btn-outline block mx-auto my-4 disabled:opacity-50"
          disabled={isFetching}
          onClick={() => isError && !isFetchNextPageError ? refetch() : fetchNextPage()}
        >
          {isFetching ? t("loading") : isError ? t("retry") : t("more")}
        </button>
      )}
    </section>
  );
}

export default Friend;
