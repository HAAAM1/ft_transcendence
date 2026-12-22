import { useInfiniteQuery, useMutation, useQuery } from "@tanstack/react-query";
import { NotificationsService } from "../client";
import { queryClient } from "../queryClient";
import { useCurrentAccount } from "./accounts";
import useCustomToast from "./useCustomToast";

export function useNotifications(visitsOnly = false)
{
  const { data: account } = useCurrentAccount();
  return useInfiniteQuery({
    queryKey: ["notifications", account?.id, "list", visitsOnly],
    enabled: !!account,
    initialPageParam: null,
    queryFn: async ({ pageParam, signal }) =>
    {
      const { data } = await NotificationsService.listNotifications({
        query: { cursor: pageParam, profile_visits_only: visitsOnly },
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
    queryFn: async ({ signal }) =>
    {
      const { data } = await NotificationsService.unreadCount({ signal, throwOnError: true });
      return data.unread;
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
    onSettled: () => queryClient.invalidateQueries({ queryKey: ["notifications", account.id] }),
    onError: () => showErrorToast(),
  });
}
