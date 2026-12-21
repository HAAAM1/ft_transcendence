import { useInfiniteQuery } from "@tanstack/react-query";
import { MessagesService } from "../client";
import { useCurrentAccount } from "./accounts";

export function useGetMessages(conversationId?: number)
{
  const { data: account } = useCurrentAccount();

  return useInfiniteQuery({
    queryKey: ["messages", account?.id, conversationId],
    enabled: !!account && !!conversationId,
    initialPageParam: null,

    queryFn: async ({ pageParam, signal }) =>
    {
      if (!conversationId)
      {
        throw new Error("Select a conversation first");
      }

      const { data } = await MessagesService.getMessages({
        path: { conversation_id: conversationId },
        query: { cursor: pageParam },
        signal,
        throwOnError: true,
      });
      return data;
    },

    getNextPageParam: (page) => page.next_cursor,
    
	select: (data) => data.pages.flatMap((page) => page.messages),
  });
}
