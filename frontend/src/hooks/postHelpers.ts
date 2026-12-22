import type { Query } from "@tanstack/react-query";
// PostRead is one post. PaginatedPosts is one page of posts.
import type { PaginatedPosts, PostRead } from "../client";
// Use the app's cache to reload data.
import { queryClient } from "../queryClient";
// Posts and comments have different names in the cache.
import { commentKeys, postKeys } from "./keys";
import useCustomToast from "./useCustomToast";
import { useTranslation } from "react-i18next";
import { NoCurrentAccountError } from "./accounts";
import { useNavigate } from "react-router";

// Each loaded page has its own list of posts.
export type PostPages = { pages: { posts: PostRead[] }[] };

// Check a single post or comment.
export function isMatchingPost(query: Query, postId: number)
{
  // The post may still be loading.
  const data = query.state.data as PostRead | PostPages | undefined;
  // Only a single post has its own ID.
  return !!data && "id" in data && data.id === postId;
}

// Check whether a feed or comment list contains the clicked post.
export function containsPostInPages(query: Query, postId: number)
{
  // Read the saved data before the pages are joined for display.
  const data = query.state.data as PostRead | PostPages | undefined;
  // Skip single posts and lists that haven't loaded yet.
  if (!data || !("pages" in data))
  {
    return false;
  }
  // Stop looking as soon as we find the ID on a page.
  return data.pages.some((page) => page.posts.some((post) => post.id === postId));
}

// Reload posts and comments together.
export function refreshPostsAndComments()
{
  // Start both requests together. Callers can wait for both to finish.
  return Promise.all([
    // Reload posts on screen and mark the rest for later.
    queryClient.invalidateQueries({ queryKey: postKeys.all }),
    // Do the same for comments.
    queryClient.invalidateQueries({ queryKey: commentKeys.all }),
  ]);
}

// Work out the heart and the like count for one post.
export function withLikeStatus(post: PostRead, liked: boolean, serverCount?: number)
{
  // Did we already count this click?
  if (post.liked_by_me === liked && serverCount === undefined)
  {
    // Keep 6 likes at 6 instead of adding the same like again.
    return post;
  }

  // Use the server's count if we have it. Otherwise add or subtract 1.
  const count = serverCount ?? (liked ? post.like_count + 1 : post.like_count - 1);
  // Copy the post and keep the count from going below 0.
  return { ...post, liked_by_me: liked, like_count: Math.max(0, count) };
}

// Join all loaded pages into one list of posts or comments.
export function selectPosts({ pages }: PostPages)
{
  return pages.flatMap((page) => page.posts);
}

export function getNextPostCursor(page: PaginatedPosts)
{
  return page.cursor;
}

export function usePostFeedback()
{
  const { showErrorToast, showSuccessToast } = useCustomToast();
  const { t } = useTranslation();
  const navigate = useNavigate();

  function onError(error: Error)
  {
    if (error instanceof NoCurrentAccountError)
    {
      navigate("/login");
      return;
    }
    showErrorToast(t(error?.message ?? ""));
  }

  return { onError, showSuccessToast };
}
