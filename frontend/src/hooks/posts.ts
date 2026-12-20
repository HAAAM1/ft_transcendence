import {
  type InfiniteData,
  matchQuery,
  useInfiniteQuery,
  useMutation,
  useQuery,
} from "@tanstack/react-query";
import {
  BookmarksService,
  FeedService,
  LikesService,
  PaginatedPosts,
  PostCreate,
  type PostSearchResult,
  PostsService,
} from "../client";
import useCustomToast from "./useCustomToast";
import { useTranslation } from "react-i18next";
import { NoCurrentAccountError, useCurrentAccount } from "./accounts";
import { useNavigate } from "react-router";
import { queryClient } from "../queryClient";
import { postKeys } from "./keys";

function selectPosts<T extends PaginatedPosts | PostSearchResult>({ pages }: InfiniteData<T>)
{
  return pages.flatMap((page) => page.posts);
}

function getNextPostCursor(page: PaginatedPosts)
{
  return page.cursor;
}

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

  return useMutation({
    mutationFn: (post: PostCreate) =>
    {
      if (!account)
      {
        throw new NoCurrentAccountError();
      }

      return PostsService.createPost({
        body: post,
        path: {
          account_id: account.id,
        },
      });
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
      queryClient.invalidateQueries({
        queryKey: postKeys.all,
        predicate: (query) =>
          !matchQuery({ queryKey: postKeys.trending }, query) &&
          !matchQuery({ queryKey: postKeys.friends }, query),
      })
      showSuccessToast()
    }
  });
}

function usePostFeedback()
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

export function useBookmarkPost()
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
      return BookmarksService.bookmarkPost({ path: { post_id } });
    },
    onError,
    onSuccess: (_, post_id) =>
    {
      queryClient.invalidateQueries({ queryKey: postKeys.detail(post_id) });
      showSuccessToast();
    },
  });
}

export function useUnbookmarkPost()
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
      return BookmarksService.unbookmarkPost({ path: { post_id } });
    },
    onError,
    onSuccess: (_, post_id) =>
    {
      queryClient.invalidateQueries({ queryKey: postKeys.detail(post_id) });
      showSuccessToast();
    },
  });
}

export function useGetProfilePosts(account_id: number)
{
  const { data } = useCurrentAccount();
  return useInfiniteQuery({
    enabled: !!data,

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

export function useGetTrending()
{
  return useInfiniteQuery({

    queryKey: postKeys.trending,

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

export function useGetFriendsPosts()
{
  return useInfiniteQuery({

    queryKey: postKeys.friends,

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
