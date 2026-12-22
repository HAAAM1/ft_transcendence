import { useState } from "react";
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
import { useTranslation } from "react-i18next";
import { NoCurrentAccountError, useCurrentAccount } from "./accounts";
import { useNavigate } from "react-router";
import { queryClient } from "../queryClient";
import { commentKeys, postKeys } from "./keys";
// Reuse the functions that join pages and reload posts.
import { getNextPostCursor, refreshPostsAndComments, selectPosts, usePostFeedback } from "./postHelpers";

export { usePostBookmark, useBookmarkPost, useGetBookmarkedPosts, useUnbookmarkPost } from "./bookmarks";
// Let the heart button import usePostLike from this file.
export { usePostLike, useLikePost, useUnlikePost, useGetLikedPosts } from "./likes";

function getNextSearchOffset(page: PostSearchResult)
{
  return page.next_offset ?? undefined;
}

export function useCreatePost()
{
  const { showErrorToast, showSuccessToast } = useCustomToast();
  const { data: account } = useCurrentAccount();
  const { t } = useTranslation();
  const navigate = useNavigate()

  const [progress, setProgress] = useState(0);
  const mutation = useMutation({
    onMutate: () => setProgress(0),
    // Wait for the upload to finish.
    mutationFn: async (post: PostCreate) =>
    {
      if (!account)
      {
        throw new NoCurrentAccountError();
      }

      const form = new FormData();
      if (post.content)
      {
        form.append("content", post.content);
      }
      if (post.file)
      {
        form.append("file", post.file);
      }

      // Send the form. The server puts the new post in response.data.
      const response: { data: PostRead } = await api.post(`/accounts/${account.id}/posts`, form, {
        onUploadProgress: ({ loaded, total }) =>
        {
          if (total)
          {
            setProgress(Math.floor(loaded * 100 / total));
          }
        },
      });
      // Return the response so the form can read the new post's ID.
      return response;
    },

    onError: (error) =>
    {
      if (error instanceof NoCurrentAccountError)
      {
        navigate("/login")
        return ;
      }
      showErrorToast(t(error?.message ?? ""));
    },

    onSuccess: () =>
    {
      // Reload open feeds, including Trending and Following.
      queryClient.invalidateQueries({ queryKey: postKeys.all });
      // Show the success message now, while the feeds reload.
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
      // Reload posts and comments after deleting the post.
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
        signal,
        path: { post_id }
      });
      return data;
    },
  });
}
