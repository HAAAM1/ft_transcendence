import { useInfiniteQuery } from "@tanstack/react-query";
import { ConversationsService } from "../client";
import { useCurrentAccount } from "./accounts";

export function useGetConversations()
{
  const { data: account } = useCurrentAccount();

  return useInfiniteQuery({
    queryKey: ["conversations", account?.id],
    enabled: !!account,
    initialPageParam: null,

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
