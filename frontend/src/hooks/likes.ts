import { useInfiniteQuery, useMutation } from "@tanstack/react-query";
import { LikesService } from "../client";
import { NoCurrentAccountError, useCurrentAccount } from "./accounts";
import { queryClient } from "../queryClient";
import { postKeys } from "./keys";
import { getNextPostCursor, selectPosts, usePostFeedback } from "./postHelpers";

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
      return LikesService.likePost({ path: { post_id } });
    },
    onError,
    onSuccess: (_, post_id) =>
    {
      queryClient.invalidateQueries({ queryKey: postKeys.detail(post_id) });
      if (account)
      {
        queryClient.invalidateQueries({ queryKey: postKeys.likedBy(account.id) });
      }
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
      return LikesService.unlikePost({ path: { post_id } });
    },
    onError,
    onSuccess: (_, post_id) =>
    {
      queryClient.invalidateQueries({ queryKey: postKeys.detail(post_id) });
      if (account)
      {
        queryClient.invalidateQueries({ queryKey: postKeys.likedBy(account.id) });
      }
      showSuccessToast();
    },
  });
}

export function useGetLikedPosts(account_id: number, limit:number = 100)
{
  return useInfiniteQuery({
    queryKey: postKeys.liked(account_id, limit),

    initialPageParam: undefined,

    queryFn: async ({ pageParam: cursor , signal }) =>
    {
      const { data } = await LikesService.getLikedPosts({
        path: { account_id: account_id },
        query: { cursor, limit },
        signal
      });
      return data;
    },

    getNextPageParam: getNextPostCursor,

    select: selectPosts,

    staleTime: 60 * 1000,
  });
}
