import { type Query, useInfiniteQuery, useMutation } from "@tanstack/react-query";
import { BookmarksService, type PostRead } from "../client";
import { NoCurrentAccountError, useCurrentAccount } from "./accounts";
import { queryClient } from "../queryClient";
import { commentKeys, postKeys } from "./keys";
import {
  type PostPages,
  containsPostInPages,
  getNextPostCursor,
  isMatchingPost,
  selectPosts,
  usePostFeedback,
} from "./postHelpers";

function updatePostBookmark(postId: number, bookmarked: boolean)
{
  function updatePost(post: PostRead)
  {
    if (post.id !== postId)
    {
      return post;
    }

    return { ...post, bookmarked_by_me: bookmarked };
  }

  function updateBookmarksInPages(data: PostPages)
  {
    const pages = data.pages.map((page) => ({ ...page, posts: page.posts.map(updatePost) }));
    return { ...data, pages };
  }

  for (const queryKey of [postKeys.all, commentKeys.all])
  {
    const singlePost = { queryKey, predicate: (query: Query) => isMatchingPost(query, postId) };
    queryClient.cancelQueries(singlePost);
    queryClient.setQueriesData(singlePost, updatePost);

    const lists = { queryKey, predicate: (query: Query) => containsPostInPages(query, postId) };
    queryClient.cancelQueries(lists);
    queryClient.setQueriesData(lists, updateBookmarksInPages);
  }
}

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
        throwOnError: true,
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
      return BookmarksService.bookmarkPost({ path: { post_id }, throwOnError: true });
    },
    onError,
    onSuccess: (_, postId) =>
    {
      if (account?.id == null)
      {
        return;
      }
      updatePostBookmark(postId, true);
      queryClient.invalidateQueries({ queryKey: postKeys.bookmarks(account.id), refetchType: "none" });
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
      return BookmarksService.unbookmarkPost({ path: { post_id }, throwOnError: true });
    },
    onError,
    onSuccess: (_, postId) =>
    {
      if (account?.id == null)
      {
        return;
      }
      updatePostBookmark(postId, false);
      queryClient.invalidateQueries({ queryKey: postKeys.bookmarks(account.id) });
      showSuccessToast();
    },
  });
}

export function usePostBookmark(post: PostRead)
{
  const bookmark = useBookmarkPost();
  const unbookmark = useUnbookmarkPost();

  const saving = bookmark.isPending && bookmark.variables === post.id;
  const removing = unbookmark.isPending && unbookmark.variables === post.id;
  const isPending = saving || removing;

  let bookmarked = post.bookmarked_by_me ?? false;

  if (saving)
  {
    bookmarked = true;
  }
  if (removing)
  {
    bookmarked = false;
  }

  function toggleBookmark()
  {
    if (isPending)
    {
      return;
    }

    if (bookmarked)
    {
      unbookmark.mutate(post.id);
    }
    else
    {
      bookmark.mutate(post.id);
    }
  }

  return { bookmarked, isPending, toggleBookmark };
}
