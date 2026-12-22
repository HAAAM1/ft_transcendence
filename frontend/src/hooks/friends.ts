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
      // Look up the friendship ID by account ID because names can repeat.
      let cursor: string | null = null;
      do
      {
        const { data } = await FriendshipsService.searchFriendRequests({
          query: { status: "accepted", display_name: profile.display_name, cursor },
          throwOnError: true,
        });
        const friend = data.friendships.find(item => item.profile.account_id === profile.account_id);
        if (friend)
        {
          await FriendshipsService.deleteFriendship({
            path: { friendship_id: friend.id },
            throwOnError: true,
          });
          return;
        }
        cursor = data.next_cursor;
      } while (cursor);

      throw new Error("Friendship not found");
    },

    onSuccess: () =>
    {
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
        query: { display_name: term || undefined, status, sort, direction, cursor: pageParam },
        signal,
      });
      return data;
    },

    getNextPageParam: (page) => page.next_cursor,
    select: (data) => data.pages.flatMap((page) => page.friendships),
  });
}
