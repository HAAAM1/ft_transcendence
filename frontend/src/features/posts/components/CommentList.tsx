import { CircleNotchIcon } from "@phosphor-icons/react";
import { useTranslation } from "react-i18next";
import { LoadingSpinner } from "../../../components/ui/LoadingSpinner";
import { useGetComments } from "../../../hooks/comments";
import Post from "./Post";

export default function CommentList({ postId }: { postId: number })
{
  const { t } = useTranslation("comments");
  const { data, isPending, isError, isFetching, isFetchNextPageError,
    isFetchingNextPage, hasNextPage, fetchNextPage, refetch } = useGetComments(postId);

  if (isPending)
  {
    return <LoadingSpinner />;
  }

  return (
    <section aria-label={t("comments")} className="border-inherit">
      {data?.map(comment => (
        <Post key={comment.id} post={comment} />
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
