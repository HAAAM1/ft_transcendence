import { type Query, useInfiniteQuery, useMutation } from "@tanstack/react-query";
import { BookmarksService, type PostRead } from "../client";
import { NoCurrentAccountError, useCurrentAccount } from "./accounts";
// Save bookmark changes in the cache.
import { queryClient } from "../queryClient";
import { commentKeys, postKeys } from "./keys";
// Reuse the same tools as the other post lists.
import {
  type PostPages,
  containsPostInPages,
  getNextPostCursor,
  isMatchingPost,
  selectPosts,
  usePostFeedback,
} from "./postHelpers";

// Save the bookmark change after the server accepts it.
function updatePostBookmark(postId: number, bookmarked: boolean)
{
  // Check one post at a time, even when it is part of a feed.
  function updatePost(post: PostRead)
  {
    // Leave the other posts alone.
    if (post.id !== postId)
    {
      return post;
    }

    // Only change the bookmark icon. Keep the heart and count as they are.
    return { ...post, bookmarked_by_me: bookmarked };
  }

  // Update a list one page at a time.
  function updateBookmarksInPages(data: PostPages)
  {
    // Check each post on each page and keep the rest of the page.
    const pages = data.pages.map((page) => ({ ...page, posts: page.posts.map(updatePost) }));
    // Keep pageParams so we can still load more posts.
    return { ...data, pages };
  }

  // Look in both places. A saved comment can also appear in Bookmarks.
  for (const queryKey of [postKeys.all, commentKeys.all])
  {
    // Find the post opened on its own.
    const singlePost = { queryKey, predicate: (query: Query) => isMatchingPost(query, postId) };
    // Stop an older request from undoing the change.
    queryClient.cancelQueries(singlePost);
    // Save the new bookmark state on the post.
    queryClient.setQueriesData(singlePost, updatePost);

    // Find the lists that contain this post.
    const lists = { queryKey, predicate: (query: Query) => containsPostInPages(query, postId) };
    // Stop older list requests from undoing the change.
    queryClient.cancelQueries(lists);
    // Update the matching post in each list without reloading the feed.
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
      // Ask the server to save this post. Run onError if it fails.
      return BookmarksService.bookmarkPost({ path: { post_id }, throwOnError: true });
    },
    onError,
    // The server saved the bookmark.
    onSuccess: (_, postId) =>
    {
      // Keep the icon filled wherever this post or comment appears.
      updatePostBookmark(postId, true);
      // Reload Bookmarks on the next visit, without fetching it now.
      queryClient.invalidateQueries({ queryKey: postKeys.bookmarks(account.id), refetchType: "none" });
      // Tell the user it worked.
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
      // Ask the server to remove the bookmark. Run onError if it fails.
      return BookmarksService.unbookmarkPost({ path: { post_id }, throwOnError: true });
    },
    onError,
    // The server removed the bookmark.
    onSuccess: (_, postId) =>
    {
      // Keep the icon empty wherever this post or comment appears.
      updatePostBookmark(postId, false);
      // Reload Bookmarks on the next visit, without fetching it now.
      queryClient.invalidateQueries({ queryKey: postKeys.bookmarks(account.id), refetchType: "none" });
      // Tell the user it worked.
      showSuccessToast();
    },
  });
}

// Give each bookmark button its own pending state.
export function usePostBookmark(post: PostRead)
{
  const bookmark = useBookmarkPost();
  const unbookmark = useUnbookmarkPost();

  // Ignore requests for a different post if the user changes pages.
  const saving = bookmark.isPending && bookmark.variables === post.id;
  const removing = unbookmark.isPending && unbookmark.variables === post.id;
  const isPending = saving || removing;

  // Use the saved value again if the request fails.
  let bookmarked = post.bookmarked_by_me ?? false;

  // Show the click while the server is working.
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
    // Ignore a second click until the first request finishes.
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
