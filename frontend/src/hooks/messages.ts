import {
  type InfiniteData,
  type QueryClient,
  useInfiniteQuery,
  useMutation,
  useQueryClient,
} from "@tanstack/react-query";
import {
  type MessageCreate,
  type MessageRead,
  type PaginatedMessages,
  MessagesService,
} from "../client";
import { NoCurrentAccountError, useCurrentAccount } from "./accounts";
import useCustomToast from "./useCustomToast";

/** Add a newly sent or received message into the first cached page right away. */
export function appendMessageToCache(
  queryClient: QueryClient,
  accountId: number,
  message: MessageRead,
)
{
  queryClient.setQueryData<InfiniteData<PaginatedMessages>>(
    ["messages", accountId, message.conversation_id],
    (old) =>
    {
      if (!old || old.pages.length === 0)
      {
        return old;
      }
      const alreadyExists = old.pages.some((page) =>
        page.messages.some((item) => item.id === message.id),
      );
      if (alreadyExists)
      {
        return old;
      }
      const [firstPage, ...restPages] = old.pages;
      return {
        ...old,
        pages: [
          { ...firstPage, messages: [message, ...firstPage.messages] },
          ...restPages,
        ],
      };
    },
  );
}

/** Remove a deleted message from every cached page right away. */
export function removeMessageFromCache(
  queryClient: QueryClient,
  accountId: number,
  conversationId: number,
  messageId: number,
)
{
  queryClient.setQueryData<InfiniteData<PaginatedMessages>>(
    ["messages", accountId, conversationId],
    (old) =>
    {
      if (!old)
      {
        return old;
      }
      return {
        ...old,
        pages: old.pages.map((page) => ({
          ...page,
          messages: page.messages.filter((item) => item.id !== messageId),
        })),
      };
    },
  );
}

export function useGetMessages(conversationId?: number)
{
  const { data: account } = useCurrentAccount();

  return useInfiniteQuery({
    queryKey: ["messages", account?.id, conversationId],
    enabled: !!account && !!conversationId,
    initialPageParam: null,
    refetchInterval: 2000,

    queryFn: async ({ pageParam, signal }) =>
    {
      if (!conversationId)
      {
        throw new Error("Select a conversation first");
      }

      const { data } = await MessagesService.getMessages({
        path: { conversation_id: conversationId },
        query: { cursor: pageParam, newest_first: true },
        signal,
        throwOnError: true,
      });
      return data;
    },

    getNextPageParam: (page) => page.next_cursor,

    select: (data) => data.pages.flatMap((page) => page.messages).reverse(),
  });
}

export function useSendMessage()
{
  const { data: account } = useCurrentAccount();
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (message: MessageCreate) =>
    {
      if (!account)
      {
        throw new NoCurrentAccountError();
      }

      const { data } = await MessagesService.sendMessage({ body: message, throwOnError: true });
      return data;
    },
    onSuccess: (message, draft) =>
    {
      appendMessageToCache(queryClient, message.sender_id, message);
      queryClient.invalidateQueries({ queryKey: ["profile", draft.recipient_id] });
      queryClient.invalidateQueries({
        queryKey: ["messages", message.sender_id, message.conversation_id],
      });
      queryClient.invalidateQueries({
        queryKey: ["conversations", message.sender_id],
      });
    },
  });
}

export function useDeleteMessage(conversationId: number)
{
  const { data: account } = useCurrentAccount();
  const queryClient = useQueryClient();
  const { showErrorToast } = useCustomToast();

  return useMutation({
    mutationFn: async (messageId: number) =>
    {
      if (!account)
      {
        throw new NoCurrentAccountError();
      }

      await MessagesService.deleteMessage({
        path: { message_id: messageId },
        throwOnError: true,
      });
    },
    onSuccess: (_, messageId) =>
    {
      if (account)
      {
        removeMessageFromCache(queryClient, account.id, conversationId, messageId);
        queryClient.invalidateQueries({ queryKey: ["messages", account.id, conversationId] });
        queryClient.invalidateQueries({ queryKey: ["conversations", account.id] });
        queryClient.invalidateQueries({ queryKey: ["chat-unread", account.id] });
      }
    },
    onError: () => showErrorToast(),
  });
}
