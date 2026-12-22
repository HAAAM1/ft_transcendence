import { CheckIcon, XIcon } from "@phosphor-icons/react";
import type { UseInfiniteQueryResult } from "@tanstack/react-query";
import { useTranslation } from "react-i18next";
import { Link } from "react-router";
import type { FriendshipRead, ProfileRead } from "../../../client";
import Avatar from "../../../components/ui/Avatar";
import { LoadingSpinner } from "../../../components/ui/LoadingSpinner";
import useFriendRequestAction from "../../../hooks/useFriendRequestAction";

interface RequestListProps {
  query: UseInfiniteQueryResult<FriendshipRead[]>;
  direction: "sent" | "received";
  search: string;
}

export default function RequestList({ query, direction, search }: RequestListProps)
{
  const { t } = useTranslation("friends");
  const empty = direction === "sent" ? "sent_empty" : "received_empty";
  const {
    data: requests,
    isPending,
    isError,
    isFetching,
    isFetchNextPageError,
    hasNextPage,
    fetchNextPage,
    refetch,
  } = query;

  if (isPending)
  {
    return <LoadingSpinner />;
  }

  return (
    <section className="p-4 border-inherit" aria-label={t(direction === "sent" ? "sent" : "requests")}>
      {requests?.length === 0 && !isError && (
        <p className="py-4 text-center">{t(search.trim() ? "no_results" : empty)}</p>
      )}
      <ul className="flex flex-col gap-2 border-inherit py-4">
        {requests?.map(request => (
          <li key={request.id} className="flex items-center gap-3 p-3 rounded-xl border border-inherit">
            <Link to={`/profile/${request.profile.account_id}`} className="flex items-center gap-3 min-w-0 flex-1">
              <Avatar size={48} src={request.profile.avatar_url ?? undefined} />
              <div className="flex flex-col min-w-0">
                <h4 className="h4 truncate">{request.profile.display_name}</h4>
                {request.profile.bio && <span className="h6 truncate text-ink-gray dark:text-ink-slate">{request.profile.bio}</span>}
              </div>
            </Link>
            <RequestActions friendshipId={request.id} profile={request.profile} />
          </li>
        ))}
      </ul>
      {isError && <p role="alert" className="text-center">{t("request_error")}</p>}
      {(isError || hasNextPage) && (
        <button
          type="button"
          className="btn-outline block mx-auto my-4 disabled:opacity-50"
          disabled={isFetching}
          onClick={() => isError && !isFetchNextPageError ? refetch() : fetchNextPage()}
        >
          {isFetching ? t("loading") : isError ? t("retry") : t("more_requests")}
        </button>
      )}
    </section>
  );
}

export function RequestActions({ friendshipId, profile }: { friendshipId: number; profile: ProfileRead })
{
  const { t } = useTranslation("friends");
  const { mutate, isPending } = useFriendRequestAction(friendshipId, profile);

  if (profile.friendship_direction === "sent")
  {
    return (
      <button
        type="button"
        disabled={isPending}
        onClick={() => mutate("cancel")}
        className="pill text-sm font-bold border border-inherit disabled:opacity-50"
      >
        {t("cancel")}
      </button>
    );
  }

  if (profile.friendship_direction !== "received")
  {
    return null;
  }

  return (
    <div className="flex items-center border-inherit gap-2">
      <button
        type="button"
        title={t("decline")}
        aria-label={t("decline")}
        disabled={isPending}
        onClick={() => mutate("decline")}
        className="pill border border-inherit p-2 disabled:opacity-50"
      >
        <XIcon weight="bold" size={20} />
      </button>
      <button
        type="button"
        title={t("accept")}
        aria-label={t("accept")}
        disabled={isPending}
        onClick={() => mutate("accept")}
        className="btn p-2 disabled:opacity-50"
      >
        <CheckIcon weight="bold" size={20} />
      </button>
    </div>
  );
}
