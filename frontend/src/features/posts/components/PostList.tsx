import { motion, useReducedMotion } from "motion/react";
import type { UseInfiniteQueryResult } from "@tanstack/react-query";
import { useTranslation } from "react-i18next";
import { useOnInView } from "react-intersection-observer";
import type { PostRead } from "../../../client";
import Post from "./Post";

interface PostListProps {
  query: UseInfiniteQueryResult<PostRead[]>;
  errorMessage?: string;
}

export default function PostList({ query, errorMessage = "Could not load posts." }: PostListProps)
{
  const { t } = useTranslation("bookmarks");
  const reduceMotion = useReducedMotion();
  const { data, isError, isFetching, isFetchNextPageError,
    isFetchingNextPage, hasNextPage, fetchNextPage, refetch } = query;

  const canLoadMore = hasNextPage && !isFetching && !isError;
  const loadMoreRef = useOnInView(inView =>
  {
    if (inView && canLoadMore)
    {
      void fetchNextPage({ cancelRefetch: false });
    }
  }, { rootMargin: "0px 0px 200px" });

  return (
    <>
      {data?.map(post => <Post key={post.id} post={post} />)}
      {isError && (
        <div className="p-3 text-center">
          <p role="alert">{errorMessage}</p>
          <button
            type="button"
            className="btn-outline mt-3 disabled:opacity-50"
            disabled={isFetching}
            onClick={() => isFetchNextPageError ? fetchNextPage() : refetch()}
          >
            {t("retry")}
          </button>
        </div>
      )}
      {(query.isLoading || isFetchingNextPage) && (
        <motion.div
          role="status"
          aria-label="Loading posts"
          animate={{ opacity: reduceMotion ? 1 : [1, 0.4, 1] }}
          transition={{ duration: 1.5, repeat: Infinity }}
        >
          {Array.from({ length: query.isLoading ? 3 : 1 }, (_, index) => (
            <div key={index} className="flex gap-3 border-b border-rule-light p-3 dark:border-rule-dim">
              <div className="size-10 rounded-full bg-current/10" />
              <div className="flex-1 space-y-3 py-2">
                <div className="h-4 w-1/3 rounded-full bg-current/15" />
                <div className="h-3 rounded-full bg-current/10" />
                <div className="h-3 w-2/3 rounded-full bg-current/10" />
                <div className="aspect-video w-full rounded-2xl bg-current/10" />
              </div>
            </div>
          ))}
        </motion.div>
      )}
      {canLoadMore && <div ref={loadMoreRef} className="h-px" />}
    </>
  );
}
