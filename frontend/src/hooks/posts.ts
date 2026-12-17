import {
  useInfiniteQuery,
  useMutation,
  useQueryClient,
} from "@tanstack/react-query";
import {
  AccountRead,
  PaginatedPosts,
  PostCreate,
  PostsService,
} from "../client";
import useCustomToast from "./useCustomToast";
import { useTranslation } from "react-i18next";
import { useCurrentAccount } from "./accounts";
import { data } from "react-router";

export function useCreatePost() {
  const { showErrorToast, showSuccessToast } = useCustomToast();
  const {data:account} = useCurrentAccount();
  const { t } = useTranslation();
  return useMutation({
    mutationFn: (post: PostCreate) => {
	  const account_id = account.id
      if (account_id == undefined) {
        throw Error("Sign in to create a post");
      }
      return PostsService.createPost({
        body: post,
        path: {
          account_id,
        },
      });
    },
    onError: (error) => {
      showErrorToast(t(error?.message ?? ""));
    },
	
    onSuccess: () => showSuccessToast(),
  });
}

export function useGetProfilePosts(account_id: number) {
	const {data} = useCurrentAccount()
  return useInfiniteQuery({
	enabled:!!data,
    queryKey: ["posts", account_id],
    queryFn: async ({ pageParam }) => {
      const { data } = await PostsService.getPosts({
        path: {
          account_id,
        },
		query:{
			cursor:pageParam	
		}
      });
      return data;
    },
    select: (result) => result.pages.flatMap((page)=>page.posts),
    initialPageParam: null,
    getNextPageParam: (lastpage: PaginatedPosts ) => {
      return lastpage.cursor;
    },
  });
}

export function useSearchPost(q: string) {
  const term = q.trim();

  return useInfiniteQuery({
    queryKey: ["posts", "search", term],
    enabled: term.length > 0,
    initialPageParam: 0,
    queryFn: async ({ pageParam, signal }) => {
      const { data } = await PostsService.searchPosts({
        query: { q: term, offset: pageParam },
        signal
      });
      return data;
    },
    getNextPageParam: (page) => page.next_offset ?? undefined,
    select: (result)=> result.pages.flatMap((page)=>page.posts)
  });
}

export function useGetLikedPosts(account_id:number) {
  const {data} = useCurrentAccount();
  
  //to be removed later
   account_id = data.id;
  return useInfiniteQuery({
    queryKey: ["posts", "liked", account_id],
    initialPageParam: undefined ,
    queryFn: async ({ pageParam, signal }) => {
      const { data } = await PostsService.getLikedPosts({
        query: pageParam === null ? undefined : { cursor: pageParam },
        signal,
      });
      return data;
    },
    getNextPageParam: (page) => page.cursor,
  });
}
