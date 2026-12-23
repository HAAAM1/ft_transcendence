import type { Query } from "@tanstack/react-query";
import type { PaginatedPosts, PostRead } from "../client";
import { queryClient } from "../queryClient";
import { commentKeys, postKeys } from "./keys";
import useCustomToast from "./useCustomToast";
import { useTranslation } from "react-i18next";
import { NoCurrentAccountError } from "./accounts";
import { useNavigate } from "react-router";

export type PostPages = { pages: { posts: PostRead[] }[] };

export function isMatchingPost(query: Query, postId: number)
{
  const data = query.state.data as PostRead | PostPages | undefined;
  return !!data && "id" in data && data.id === postId;
}

export function containsPostInPages(query: Query, postId: number)
{
  const data = query.state.data as PostRead | PostPages | undefined;
  if (!data || !("pages" in data))
  {
    return false;
  }
  return data.pages.some((page) => page.posts.some((post) => post.id === postId));
}

export function refreshPostsAndComments()
{
  return Promise.all([
    queryClient.invalidateQueries({ queryKey: postKeys.all }),
    queryClient.invalidateQueries({ queryKey: commentKeys.all }),
  ]);
}

export function withLikeStatus(post: PostRead, liked: boolean, serverCount?: number)
{
  if (post.liked_by_me === liked && serverCount === undefined)
  {
    return post;
  }

  const count = serverCount ?? (liked ? post.like_count + 1 : post.like_count - 1);
  return { ...post, liked_by_me: liked, like_count: Math.max(0, count) };
}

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
