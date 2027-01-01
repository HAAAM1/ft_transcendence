import { useInfiniteQuery, useMutation, useQuery } from "@tanstack/react-query";
import { NotificationsService } from "../client";
import { queryClient } from "../queryClient";
import { useCurrentAccount } from "./accounts";
import useCustomToast from "./useCustomToast";

export function useNotifications()
{
  const { data: account } = useCurrentAccount();
  return useInfiniteQuery({
    queryKey: ["notifications", account?.id, "list"],
    enabled: !!account,
    initialPageParam: null,
    queryFn: async ({ pageParam, signal }) =>
    {
      const { data } = await NotificationsService.listNotifications({
        query: { cursor: pageParam },
        signal,
        throwOnError: true,
      });
      return data;
    },
    getNextPageParam: page => page.next_cursor,
    select: data => data.pages.flatMap(page => page.notifications),
  });
}

export function useUnreadCount(accountId: number)
{
  return useQuery({
    queryKey: ["notifications", accountId, "unread"],
    refetchInterval: 5000,
    queryFn: async ({ signal }) =>
    {
      const { data } = await NotificationsService.unreadCount({ signal, throwOnError: true });
      return data.unread;
    },
  });
}

export function useChatUnreadCounts()
{
  const { data: account } = useCurrentAccount();
  return useQuery({
    queryKey: ["chat-unread", account?.id],
    enabled: !!account,
    refetchInterval: 5000,
    queryFn: async () =>
    {
      const { data } = await NotificationsService.getChatUnread({ throwOnError: true });
      return data;
    },
  });
}

export function useMarkChatRead()
{
  return useMutation({
    mutationFn: (conversationId: number) => NotificationsService.markChatRead({
      path: { conversation_id: conversationId },
      throwOnError: true,
    }),
    onSuccess: () =>
    {
      void queryClient.invalidateQueries({ queryKey: ["chat-unread"] });
    },
  });
}

export function useMarkRead()
{
  const { data: account } = useCurrentAccount();
  const { showErrorToast } = useCustomToast();
  return useMutation({
    mutationFn: async (id: number) =>
    {
      await NotificationsService.markRead({ path: { notification_id: id }, throwOnError: true });
    },
    onSettled: () =>
    {
      if (account?.id == null)
      {
        return;
      }
      return queryClient.invalidateQueries({ queryKey: ["notifications", account.id] });
    },
    onError: () => showErrorToast(),
  });
}
