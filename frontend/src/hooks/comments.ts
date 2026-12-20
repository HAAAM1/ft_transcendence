import {
  useInfiniteQuery,
  useMutation,
  useQuery,
} from "@tanstack/react-query";
import { useTranslation } from "react-i18next";
import { useNavigate } from "react-router";
import { type CommentCreate, CommentsService, type PaginatedComments } from "../client";
import { queryClient } from "../queryClient";
import { NoCurrentAccountError, useCurrentAccount } from "./accounts";
import { commentKeys, postKeys } from "./keys";
import useCustomToast from "./useCustomToast";

function selectComments({ pages }: { pages: PaginatedComments[] })
{
  return pages.flatMap((page) => page.comments);
}

function getNextCommentCursor(page: PaginatedComments)
{
  return page.cursor;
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
    select: selectComments,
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
    mutationFn: (comment: CommentCreate) =>
    {
      if (!account)
      {
        throw new NoCurrentAccountError();
      }
      return CommentsService.createComment({ path: { post_id }, body: comment });
    },
    onError,
    onSuccess: () =>
    {
      queryClient.invalidateQueries({ queryKey: commentKeys.list(post_id) });
      queryClient.invalidateQueries({ queryKey: postKeys.detail(post_id) });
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
      return CommentsService.deleteComment({ path: { post_id, comment_id } });
    },
    onError,
    onSuccess: (_, comment_id) =>
    {
      queryClient.removeQueries({ queryKey: commentKeys.detail(post_id, comment_id) });
      queryClient.invalidateQueries({ queryKey: commentKeys.list(post_id) });
      queryClient.invalidateQueries({ queryKey: postKeys.detail(post_id) });
      showSuccessToast();
    },
  });
}
