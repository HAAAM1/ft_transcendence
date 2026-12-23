import { api } from "../api";
import { useUploadProgress } from "./useUploadProgress";
import {
  useInfiniteQuery,
  useMutation,
  useQuery,
} from "@tanstack/react-query";
import { useTranslation } from "react-i18next";
import { useNavigate } from "react-router";
import { CommentsService, PostsService, type PaginatedPosts, type PostCreate, type PostRead } from "../client";
import { NoCurrentAccountError, useCurrentAccount } from "./accounts";
import { commentKeys, postKeys } from "./keys";
import { queryClient } from "../queryClient";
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
        throwOnError: true,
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
        throwOnError: true,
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
  const { showSuccessToast } = useCustomToast();
  const { progress, onUploadProgress, resetProgress } = useUploadProgress();
  const navigate = useNavigate();

  const mutation = useMutation({
    onMutate: resetProgress,
    mutationFn: (comment: PostCreate) =>
    {
      if (!account)
      {
        throw new NoCurrentAccountError();
      }
      return api.postForm<PostRead>(`/posts/${post_id}/comments`, comment, { onUploadProgress });
    },
    onError: error =>
    {
      if (error instanceof NoCurrentAccountError)
      {
        navigate("/login");
      }
    },
    onSuccess: () =>
    {
      refreshPostsAndComments();
      showSuccessToast();
    },
  });

  const uploadProgress = mutation.isPending && mutation.variables.file ? progress : null;
  return { ...mutation, uploadProgress };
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
      queryClient.removeQueries({ queryKey: commentKeys.detail(post_id, comment_id) });
      queryClient.removeQueries({ queryKey: postKeys.detail(comment_id) });
      queryClient.removeQueries({ queryKey: commentKeys.byPost(comment_id) });
      refreshPostsAndComments();
      showSuccessToast();
    },
  });
}
