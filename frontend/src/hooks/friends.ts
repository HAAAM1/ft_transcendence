import { useInfiniteQuery, useMutation } from "@tanstack/react-query";
import { FriendshipsService } from "../client";
import { queryClient } from "../queryClient";
import { useCurrentAccount } from "./accounts";
import useCustomToast from "./useCustomToast";

export function useGetFriends()
{
  const { data: account } = useCurrentAccount();

  return useInfiniteQuery({
    queryKey: ["friends", account?.id],
    enabled: !!account,
    initialPageParam: null,
    
	queryFn: async ({ pageParam, signal }) =>
    {
      const { data } = await FriendshipsService.getFriendships({
        query: { cursor: pageParam },
        signal,
      });
      return data;
    },

    getNextPageParam: (page) => page.next_cursor,
    select: (data) => data.pages.flatMap((page) => page.friendships),
  });
}

export function useSendFriendRequest()
{
  const { showSuccessToast, showErrorToast } = useCustomToast();

  return useMutation({

    mutationFn: async (accountId: number) =>
    {
      const { data } = await FriendshipsService.sendFriendRequest({
        body: { addressee_id: accountId },
        throwOnError: true,
      });
      return data;
    },

    onSuccess: (request) =>
    {
      queryClient.invalidateQueries({ queryKey: ["sentFriendRequests", request.requester_id] });
      showSuccessToast();
    },

	onError: () => showErrorToast(),
  });
}

export function useGetSentFriendRequests()
{
  const { data: account } = useCurrentAccount();

  return useInfiniteQuery({
    queryKey: ["sentFriendRequests", account?.id],
    enabled: !!account,
    initialPageParam: null,
    
	queryFn: async ({ pageParam, signal }) =>
    {
      const { data } = await FriendshipsService.getSentFriendRequests({
        query: { cursor: pageParam },
        signal,
      });
      return data;
    },

    getNextPageParam: (page) => page.next_cursor,
    select: (data) => data.pages.flatMap((page) => page.friendships),
  });
}

export function useGetReceivedFriendRequests()
{
  const { data: account } = useCurrentAccount();

  return useInfiniteQuery({
    queryKey: ["receivedFriendRequests", account?.id],
    enabled: !!account,
    initialPageParam: null,

    queryFn: async ({ pageParam, signal }) =>
    {
      const { data } = await FriendshipsService.getReceivedRequests({
        query: { cursor: pageParam },
        signal,
      });
      return data;
    },

    getNextPageParam: (page) => page.next_cursor,
    select: (data) => data.pages.flatMap((page) => page.friendships),
  });
}
