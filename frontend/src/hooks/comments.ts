import {
  useInfiniteQuery,
  useMutation,
  useQuery,
} from "@tanstack/react-query";
import { useTranslation } from "react-i18next";
import { useNavigate } from "react-router";
// Comments use the same text and file fields as posts.
import { CommentsService, PostsService, type PaginatedPosts, type PostCreate } from "../client";
import { NoCurrentAccountError, useCurrentAccount } from "./accounts";
import { commentKeys, postKeys } from "./keys";
// Use the cache to remove a deleted comment.
import { queryClient } from "../queryClient";
// A comment has the same fields as a post, so we can reuse these functions.
import { refreshPostsAndComments, selectPosts } from "./postHelpers";
import useCustomToast from "./useCustomToast";

function getNextCommentCursor(page: PaginatedPosts)
{
  return page.cursor;
}

export function useGetProfileComments(account_id: number, enabled = true)
{
  return useInfiniteQuery({
    queryKey: commentKeys.profile(account_id),
    enabled,
    initialPageParam: null,
    queryFn: async ({ pageParam, signal }) =>
    {
      const { data } = await PostsService.getAccountComments({
        path: { account_id },
        query: { cursor: pageParam },
        signal,
        throwOnError: true,
      });
      return data;
    },
    select: selectPosts,
    getNextPageParam: getNextCommentCursor,
  });
}

export function useGetComments(post_id: number)
{
  return useInfiniteQuery({
    queryKey: commentKeys.list(post_id),
    initialPageParam: null,
    queryFn: async ({ pageParam, signal }) =>
    {
      const { data } = await CommentsService.getComments({
        path: { post_id },
        query: { cursor: pageParam },
        signal,
      });
      return data;
    },
    select: selectPosts,
    getNextPageParam: getNextCommentCursor,
  });
}

export function useGetComment(post_id: number, comment_id: number)
{
  return useQuery({
    queryKey: commentKeys.detail(post_id, comment_id),
    queryFn: async ({ signal }) =>
    {
      const { data } = await CommentsService.getComment({
        path: { post_id, comment_id },
        signal,
      });
      return data;
    },
  });
}

function useCommentFeedback()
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

export function useCreateComment(post_id: number)
{
  const { data: account } = useCurrentAccount();
  const { onError, showSuccessToast } = useCommentFeedback();

  return useMutation({
    // A comment can include text and a file.
    mutationFn: (comment: PostCreate) =>
    {
      if (!account)
      {
        throw new NoCurrentAccountError();
      }
      // Send the comment to this post. Run onError if the request fails.
      return CommentsService.createComment({ path: { post_id }, body: comment, throwOnError: true });
    },
    onError,
    onSuccess: () =>
    {
      // Reload the replies and the post's comment count.
      refreshPostsAndComments();
      showSuccessToast();
    },
  });
}

export function useDeleteComment(post_id: number)
{
  const { data: account } = useCurrentAccount();
  const { onError, showSuccessToast } = useCommentFeedback();

  return useMutation({
    mutationFn: (comment_id: number) =>
    {
      if (!account)
      {
        throw new NoCurrentAccountError();
      }
      return CommentsService.deleteComment({ path: { post_id, comment_id }, throwOnError: true });
    },
    onError,
    onSuccess: (_, comment_id) =>
    {
      // Remove the copy saved under this post.
      queryClient.removeQueries({ queryKey: commentKeys.detail(post_id, comment_id) });
      // Remove the copy saved when we opened the comment as a post.
      queryClient.removeQueries({ queryKey: postKeys.detail(comment_id) });
      // Remove the replies saved under this comment.
      queryClient.removeQueries({ queryKey: commentKeys.byPost(comment_id) });
      // Reload the list and the comment count.
      refreshPostsAndComments();
      showSuccessToast();
    },
  });
}
