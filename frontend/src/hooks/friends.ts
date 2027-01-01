import { useInfiniteQuery, useMutation } from "@tanstack/react-query";
import {
  FriendshipsService,
  type FriendshipDirection,
  type FriendshipSort,
  type FriendshipStatus,
  type ProfileRead,
} from "../client";
import { queryClient } from "../queryClient";
import { useCurrentAccount } from "./accounts";
import { postKeys } from "./keys";
import { profileQuery } from "./profile";
import useCustomToast from "./useCustomToast";

export function useGetFriends(enabled = true)
{
  const { data: account } = useCurrentAccount();

  return useInfiniteQuery({
    queryKey: ["friends", account?.id],
    enabled: !!account && enabled,
    initialPageParam: null,

    queryFn: async ({ pageParam, signal }) =>
    {
      const { data } = await FriendshipsService.getFriendships({
        throwOnError: true,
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
      queryClient.invalidateQueries({ queryKey: profileQuery(request.addressee_id).queryKey });
      queryClient.invalidateQueries({ queryKey: ["sentFriendRequests", request.requester_id] });
      queryClient.invalidateQueries({ queryKey: ["searchFriendRequests", request.requester_id, "pending"] });
      showSuccessToast();
    },

    onError: () => showErrorToast(),
  });
}

export function useRemoveFriend(profile: ProfileRead)
{
  const { data: account } = useCurrentAccount();
  const { showSuccessToast, showErrorToast } = useCustomToast();

  return useMutation({
    mutationFn: async () =>
    {
      if (!profile.friendship_id)
      {
        throw new Error("Friendship not found");
      }
      await FriendshipsService.deleteFriendship({
        path: { friendship_id: profile.friendship_id },
        throwOnError: true,
      });
    },

    onSuccess: () =>
    {
      if (account?.id == null)
      {
        return;
      }
      queryClient.invalidateQueries({ queryKey: ["friends", account.id] });
      queryClient.invalidateQueries({ queryKey: ["searchFriendRequests", account.id, "accepted"] });
      queryClient.invalidateQueries({ queryKey: postKeys.friends });
      queryClient.invalidateQueries({ queryKey: profileQuery(profile.account_id).queryKey });
      queryClient.invalidateQueries({ queryKey: profileQuery(account.id).queryKey });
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
        throwOnError: true,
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
        throwOnError: true,
        query: { cursor: pageParam },
        signal,
      });
      return data;
    },

    getNextPageParam: (page) => page.next_cursor,
    select: (data) => data.pages.flatMap((page) => page.friendships),
  });
}

export function useSearchFriendRequests(
  displayName: string = "",
  status: FriendshipStatus = "pending",
  sort: FriendshipSort = "asc",
  direction?: FriendshipDirection,
)
{
  const { data: account } = useCurrentAccount();
  const term = displayName.trim();

  return useInfiniteQuery({
    queryKey: ["searchFriendRequests", account?.id, status, term, sort, direction],
    enabled: !!account,
    initialPageParam: null,

    queryFn: async ({ pageParam, signal }) =>
    {
      const { data } = await FriendshipsService.searchFriendRequests({
        throwOnError: true,
        query: { display_name: term || undefined, status, sort, direction, cursor: pageParam },
        signal,
      });
      return data;
    },

    getNextPageParam: (page) => page.next_cursor,
    select: (data) => data.pages.flatMap((page) => page.friendships),
  });
}
