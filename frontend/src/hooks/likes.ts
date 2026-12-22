// Use React Query to load liked posts and send likes.
import { type Query, useInfiniteQuery, useMutation } from "@tanstack/react-query";
// Use LikesService to call the API. PostRead is the type of one post.
import { LikesService, type PostRead } from "../client";
// Get the cache used by the app.
import { queryClient } from "../queryClient";
// Check who is logged in.
import { NoCurrentAccountError, useCurrentAccount } from "./accounts";
// Check both post and comment caches.
import { commentKeys, postKeys } from "./keys";
// Reuse the code that shows likes and loads more posts.
import {
  type PostPages,
  containsPostInPages,
  getNextPostCursor,
  isMatchingPost,
  selectPosts,
  usePostFeedback,
  withLikeStatus,
} from "./postHelpers";

// Save a like or unlike after the server accepts it.
function updatePostLike(postId: number, liked: boolean, serverCount?: number)
{
  // Check one post at a time, even when it is part of a feed.
  function updatePost(post: PostRead)
  {
    // If we clicked post 42, leave post 43 alone.
    if (post.id !== postId)
    {
      return post;
    }

    // Change the heart and count together.
    return withLikeStatus(post, liked, serverCount);
  }

  // Update a list one page at a time.
  function updateLikesInPages(data: PostPages)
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
    // Save the new like state on the post.
    queryClient.setQueriesData(singlePost, updatePost);

    // Find the lists that contain this post.
    const lists = { queryKey, predicate: (query: Query) => containsPostInPages(query, postId) };
    // Stop older list requests from undoing the change.
    queryClient.cancelQueries(lists);
    // Update the matching post in each list without reloading the feed.
    queryClient.setQueriesData(lists, updateLikesInPages);
  }
}

export function useLikePost()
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
      // Send the post ID. If the request fails, run onError.
      return LikesService.likePost({ path: { post_id }, throwOnError: true });
    },
    onError,
    // Get the server's reply and the ID we passed to mutate.
    onSuccess: ({ data }, postId) =>
    {
      // Use the exact count the server sent back.
      updatePostLike(postId, true, data.like_count);
      // Refresh Liked Posts the next time it loads. Skip the request now.
      queryClient.invalidateQueries({ queryKey: postKeys.likedBy(account.id), refetchType: "none" });
      showSuccessToast();
    },
  });
}

export function useUnlikePost()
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
      // Ask the server to remove the like. Run onError if it fails.
      return LikesService.unlikePost({ path: { post_id }, throwOnError: true });
    },
    onError,
    // The server sends no data back. We still have the post ID.
    onSuccess: (_, postId) =>
    {
      // Remove one like from the saved count.
      updatePostLike(postId, false);
      // Remove the post from our own Likes tab when it is open.
      queryClient.invalidateQueries({ queryKey: postKeys.likedBy(account.id) });
      showSuccessToast();
    },
  });
}

// Use this hook to connect a heart button to a post.
export function usePostLike(post: PostRead)
{
  // Get the function that adds a like.
  const like = useLikePost();
  // Get the function that removes a like.
  const unlike = useUnlikePost();
  // Only show a pending click on the post that was clicked.
  const liking = like.isPending && like.variables === post.id;
  const unliking = unlike.isPending && unlike.variables === post.id;
  const isPending = liking || unliking;

  // Start with the saved values so a failed click rolls back automatically.
  let liked = post.liked_by_me;
  let likeCount = post.like_count;

  // Fill the heart now. Skip the extra like if the cache already has it.
  if (liking && !liked)
  {
    liked = true;
    likeCount++;
  }

  // Empty the heart and keep the count at zero or above.
  if (unliking && liked)
  {
    liked = false;
    likeCount = Math.max(0, likeCount - 1);
  }

  // Run this when the user clicks the heart.
  function toggleLike()
  {
    // Are we still waiting for the last click?
    if (isPending)
    {
      // Ignore the extra click.
      return;
    }
    // Is the heart already filled?
    if (liked)
    {
      // Remove the like.
      unlike.mutate(post.id);
    }
    // The heart is empty.
    else
    {
      // Add a like.
      like.mutate(post.id);
    }
  }

  // Give the button its heart state, count, loading flag, and click function.
  return { liked, likeCount, isPending, toggleLike };
}

export function useGetLikedPosts(account_id: number, limit = 100, enabled = true)
{
  return useInfiniteQuery({
    queryKey: postKeys.liked(account_id, limit),
    enabled,

    initialPageParam: undefined,

    queryFn: async ({ pageParam: cursor , signal }) =>
    {
      const { data } = await LikesService.getLikedPosts({
        path: { account_id: account_id },
        query: { cursor, limit },
        signal,
        throwOnError: true,
      });
      return data;
    },

    getNextPageParam: getNextPostCursor,

    select: selectPosts,

    staleTime: 60 * 1000,
  });
}
