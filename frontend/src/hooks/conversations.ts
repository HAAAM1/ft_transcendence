import { useInfiniteQuery, useQuery } from "@tanstack/react-query";
import { ConversationsService } from "../client";
import { useCurrentAccount } from "./accounts";

export function useGetConversations()
{
  const { data: account } = useCurrentAccount();

  return useInfiniteQuery({
    queryKey: ["conversations", account?.id],
    enabled: !!account,
    initialPageParam: null,
    refetchInterval: 5000,

    queryFn: async ({ pageParam, signal }) =>
    {
      const { data } = await ConversationsService.getConversations({
        query: { cursor: pageParam },
        signal,
        throwOnError: true,
      });
      return data;
    },

    getNextPageParam: (page) => page.cursor,

    select: (data) => data.pages.flatMap((page) => page.conversations),
  });
}

export function useGetConversation(conversationId?: number)
{
  const { data: account } = useCurrentAccount();

  return useQuery({
    queryKey: ["conversations", account?.id, conversationId],
    enabled: !!account && !!conversationId,
    refetchInterval: 5000,
    queryFn: async ({ signal }) =>
    {
      if (!conversationId)
      {
        throw new Error("Select a conversation first");
      }

      const { data } = await ConversationsService.getConversation({
        path: { conversation_id: conversationId },
        signal,
        throwOnError: true,
      });
      return data;
    },
  });
}
