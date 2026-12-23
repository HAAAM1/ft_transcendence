import { useUploadProgress } from "./useUploadProgress";
import { api } from "../api";
import {
  useInfiniteQuery,
  useMutation,
  useQuery,
} from "@tanstack/react-query";
import {
  FeedService,
  type PostCreate,
  type PostRead,
  type PostSearchResult,
  PostsService,
} from "../client";
import useCustomToast from "./useCustomToast";
import { NoCurrentAccountError, useCurrentAccount } from "./accounts";
import { useNavigate } from "react-router";
import { queryClient } from "../queryClient";
import { commentKeys, postKeys } from "./keys";
import { getNextPostCursor, refreshPostsAndComments, selectPosts, usePostFeedback } from "./postHelpers";

export { usePostBookmark, useBookmarkPost, useGetBookmarkedPosts, useUnbookmarkPost } from "./bookmarks";
export { usePostLike, useLikePost, useUnlikePost, useGetLikedPosts } from "./likes";

function getNextSearchOffset(page: PostSearchResult)
{
  return page.next_offset ?? undefined;
}

export function useCreatePost()
{
  const { showSuccessToast } = useCustomToast();
  const { data: account } = useCurrentAccount();
  const navigate = useNavigate();

  const { progress, onUploadProgress, resetProgress } = useUploadProgress();
  const mutation = useMutation({
    onMutate: resetProgress,
    mutationFn: async (post: PostCreate) =>
    {
      if (!account)
      {
        throw new NoCurrentAccountError();
      }

      return api.postForm<PostRead>(`/accounts/${account.id}/posts`, post, { onUploadProgress });
    },

    onError: (error) =>
    {
      if (error instanceof NoCurrentAccountError)
      {
        navigate("/login");
      }
    },

    onSuccess: () =>
    {
      queryClient.invalidateQueries({ queryKey: postKeys.all });
      showSuccessToast();
    }
  });

  const uploadProgress = mutation.isPending && mutation.variables.file ? progress : null;
  return { ...mutation, uploadProgress };
}

export function useDeletePost()
{
  const { data: account } = useCurrentAccount();
  const { onError, showSuccessToast } = usePostFeedback();

  return useMutation({
    mutationFn: async (post_id: number) =>
    {
      if (!account)
      {
        throw new NoCurrentAccountError();
      }
      await PostsService.deletePost({ path: { post_id }, throwOnError: true });
    },
    onError,
    onSuccess: (_, post_id) =>
    {
      queryClient.removeQueries({ queryKey: postKeys.detail(post_id) });
      queryClient.removeQueries({ queryKey: commentKeys.byPost(post_id) });
      refreshPostsAndComments();
      showSuccessToast();
    },
  });
}

export function useGetProfilePosts(account_id: number, enabled = true)
{
  const { data } = useCurrentAccount();
  return useInfiniteQuery({
    enabled: !!data && enabled,

    queryKey: postKeys.profile(account_id),

    queryFn: async ({ pageParam, signal }) =>
    {
      const { data } = await PostsService.getPosts({
        throwOnError: true,
        signal,
        path: {
          account_id,
        },
        query: {
          cursor: pageParam,
        },
      });
      return data;
    },

    select: selectPosts,

    initialPageParam: null,

    getNextPageParam: getNextPostCursor,
  });
}

export function useSearchPost(term: string)
{
  return useInfiniteQuery({

    queryKey: postKeys.search(term),

    enabled: term.length > 0,

    initialPageParam: 0,

    queryFn: async ({ pageParam, signal }) =>
    {
      const { data } = await PostsService.searchPosts({
        throwOnError: true,
        signal,
        query: { q: term, offset: pageParam },
      });
      return data;
    },

    getNextPageParam: getNextSearchOffset,

    select: selectPosts,

  });
}

export function useGetTrending(enabled = true)
{
  return useInfiniteQuery({

    queryKey: postKeys.trending,
    enabled,

    initialPageParam: undefined,

    queryFn: async ({ pageParam, signal }) =>
    {
      const { data } = await FeedService.getTrendingPosts({
        throwOnError: true,
        query: { cursor: pageParam },
        signal
      });
      return data;
    },

    select: selectPosts,

    getNextPageParam: getNextPostCursor,
  });
}

export function useGetFriendsPosts(enabled = true)
{
  return useInfiniteQuery({

    queryKey: postKeys.friends,
    enabled,

    initialPageParam: undefined,

    queryFn: async ({ pageParam, signal }) =>
    {
      const { data } = await FeedService.getFriendsPosts({
        throwOnError: true,
        query: { cursor: pageParam },
        signal
      });
      return data;
    },

    select: selectPosts,

    getNextPageParam: getNextPostCursor,
  });
}

export function useGetPost(post_id : number)
{
  return useQuery({

    queryKey: postKeys.detail(post_id),

    queryFn: async ({ signal }) =>
    {
      const { data } = await PostsService.getPost({
        throwOnError: true,
        signal,
        path: { post_id }
      });
      return data;
    },
  });
}
