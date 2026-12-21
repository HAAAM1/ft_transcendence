import { useInfiniteQuery, useMutation } from "@tanstack/react-query";
import { BookmarksService } from "../client";
import { NoCurrentAccountError, useCurrentAccount } from "./accounts";
import { queryClient } from "../queryClient";
import { postKeys } from "./keys";
import { getNextPostCursor, selectPosts, usePostFeedback } from "./postHelpers";

export function useGetBookmarkedPosts()
{
  const { data: account } = useCurrentAccount();

  return useInfiniteQuery({
    queryKey: postKeys.bookmarks(account?.id),
    enabled: !!account,
    initialPageParam: null,
    queryFn: async ({ pageParam, signal }) =>
    {
      const { data } = await BookmarksService.getBookmarkedPosts({
        query: { cursor: pageParam },
        signal,
      });
      return data;
    },
    getNextPageParam: getNextPostCursor,
    select: selectPosts,
  });
}

export function useBookmarkPost()
{
  const { data: account } = useCurrentAccount();
  const { onError, showSuccessToast } = usePostFeedback();

  return useMutation({
    mutationFn: (post_id: number) =>
    {
      if (!account)
      {
        throw new NoCurrentAccountError();
      }
      return BookmarksService.bookmarkPost({ path: { post_id } });
    },
    onError,
    onSuccess: (_, post_id) =>
    {
      queryClient.invalidateQueries({ queryKey: postKeys.detail(post_id) });
      if (account)
      {
        queryClient.invalidateQueries({ queryKey: postKeys.bookmarks(account.id) });
      }
      showSuccessToast();
    },
  });
}

export function useUnbookmarkPost()
{
  const { data: account } = useCurrentAccount();
  const { onError, showSuccessToast } = usePostFeedback();

  return useMutation({
    mutationFn: (post_id: number) =>
    {
      if (!account)
      {
        throw new NoCurrentAccountError();
      }
      return BookmarksService.unbookmarkPost({ path: { post_id } });
    },
    onError,
    onSuccess: (_, post_id) =>
    {
      queryClient.invalidateQueries({ queryKey: postKeys.detail(post_id) });
      if (account)
      {
        queryClient.invalidateQueries({ queryKey: postKeys.bookmarks(account.id) });
      }
      showSuccessToast();
    },
  });
}
