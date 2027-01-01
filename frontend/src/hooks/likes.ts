import { type Query, useInfiniteQuery, useMutation } from "@tanstack/react-query";
import { LikesService, type PostRead } from "../client";
import { queryClient } from "../queryClient";
import { NoCurrentAccountError, useCurrentAccount } from "./accounts";
import { commentKeys, postKeys } from "./keys";
import {
  type PostPages,
  containsPostInPages,
  getNextPostCursor,
  isMatchingPost,
  selectPosts,
  usePostFeedback,
  withLikeStatus,
} from "./postHelpers";

function updatePostLike(postId: number, liked: boolean, serverCount?: number)
{
  function updatePost(post: PostRead)
  {
    if (post.id !== postId)
    {
      return post;
    }

    return withLikeStatus(post, liked, serverCount);
  }

  function updateLikesInPages(data: PostPages)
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
      return LikesService.likePost({ path: { post_id }, throwOnError: true });
    },
    onError,
    onSuccess: ({ data }, postId) =>
    {
      if (account?.id == null)
      {
        return;
      }
      updatePostLike(postId, true, data.like_count);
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
      return LikesService.unlikePost({ path: { post_id }, throwOnError: true });
    },
    onError,
    onSuccess: (_, postId) =>
    {
      if (account?.id == null)
      {
        return;
      }
      updatePostLike(postId, false);
      queryClient.invalidateQueries({ queryKey: postKeys.likedBy(account.id) });
      showSuccessToast();
    },
  });
}

export function usePostLike(post: PostRead)
{
  const like = useLikePost();
  const unlike = useUnlikePost();
  const liking = like.isPending && like.variables === post.id;
  const unliking = unlike.isPending && unlike.variables === post.id;
  const isPending = liking || unliking;

  let liked = post.liked_by_me;
  let likeCount = post.like_count;

  if (liking && !liked)
  {
    liked = true;
    likeCount++;
  }

  if (unliking && liked)
  {
    liked = false;
    likeCount = Math.max(0, likeCount - 1);
  }

  function toggleLike()
  {
    if (isPending)
    {
      return;
    }
    if (liked)
    {
      unlike.mutate(post.id);
    }
    else
    {
      like.mutate(post.id);
    }
  }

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
