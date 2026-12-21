import { CircleNotchIcon, DotsThreeIcon as DotsThree, TrashIcon } from "@phosphor-icons/react";
import { useCurrentAccount } from "../../../hooks/accounts";
import PostTime from "./PostTime";
import { useTranslation } from "react-i18next";
import { Link } from "react-router";
import Avatar from "../../../components/ui/Avatar";
import { LoadingSpinner } from "../../../components/ui/LoadingSpinner";
import { useDeleteComment, useGetComments } from "../../../hooks/comments";

export default function CommentList({ postId }: { postId: number })
{
  const { t } = useTranslation("comments");
  const { data: account } = useCurrentAccount();
  const deletion = useDeleteComment(postId);
  const { data, isPending, isError, isFetching, isFetchNextPageError,
    isFetchingNextPage, hasNextPage, fetchNextPage, refetch } = useGetComments(postId);

  if (isPending)
  {
    return <LoadingSpinner />;
  }

  return (
    <section aria-label={t("comments")} className="border-inherit">
      {data?.map(({ id, author, content, creation_date }) => (
        <article key={id} className="flex gap-3 p-3 border-b border-inherit">
          <Link to={`/profile/${author.account_id}`} aria-label={author.display_name} className="shrink-0 self-start">
            <Avatar src={author.avatar_url} />
          </Link>
          <div className="min-w-0 flex-1">
            <div className="flex items-center">
              <div className="flex min-w-0 flex-1 items-center">
                <Link to={`/profile/${author.account_id}`} className="h5 truncate">{author.display_name}</Link>
                <PostTime date={creation_date} />
              </div>
              {(account?.id === author.account_id || account?.role?.name === "ADMIN") && (
                <>
                  <button
                    type="button"
                    aria-label={t("options")}
                    popoverTarget={`comment-menu-${id}`}
                    disabled={deletion.isPending}
                    className="pill p-2 group"
                  >
                    <DotsThree size={20} weight="bold" className="text-ink-gray dark:text-ink-slate group-hover:text-ink-white" />
                  </button>
                  <div id={`comment-menu-${id}`} popover="auto"
                    className="card comment-menu p-0 shadow-lg">
                    <button
                      type="button"
                      popoverTarget={`comment-menu-${id}`}
                      popoverTargetAction="hide"
                      className="flex items-center gap-2 whitespace-nowrap p-3 font-semibold text-red-800 dark:text-red-300 cursor-pointer"
                      onClick={() => deletion.mutate(id)}
                    >
                      <TrashIcon size={18} />
                      {t("delete")}
                    </button>
                  </div>
                </>
              )}
            </div>
            <p dir="auto" className="whitespace-pre-wrap break-normal wrap-anywhere">{content}</p>
          </div>
        </article>
      ))}
      {isError && <p role="alert" className="p-3 text-center">{t("error")}</p>}
      {isFetchingNextPage && (
        <div role="status" className="flex justify-center my-4">
          <CircleNotchIcon size={24} className="animate-spin text-primary" />
          <span className="sr-only">{t("more")}</span>
        </div>
      )}
      {!isFetchingNextPage && (isError || hasNextPage) && (
        <button
          type="button"
          className="btn-outline block mx-auto my-4 disabled:opacity-50"
          disabled={isFetching}
          onClick={() => isError && !isFetchNextPageError ? refetch() : fetchNextPage()}
        >
          {t(isError ? "retry" : "more")}
        </button>
      )}
    </section>
  );
}
