import { useInfiniteQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { type BodySendAudioMessage, type MessageCreate, MessagesService } from "../client";
import { NoCurrentAccountError, useCurrentAccount } from "./accounts";
import useCustomToast from "./useCustomToast";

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
  const { showErrorToast } = useCustomToast();

  return useMutation({
    mutationFn: async (message: MessageCreate | BodySendAudioMessage) =>
    {
      if (!account)
      {
        throw new NoCurrentAccountError();
      }

      const { data } = "audio" in message
        ? await MessagesService.sendAudioMessage({ body: message, throwOnError: true })
        : await MessagesService.sendMessage({ body: message, throwOnError: true });
      return data;
    },
    onSuccess: (message, draft) =>
    {
      queryClient.invalidateQueries({ queryKey: ["profile", draft.recipient_id] });
      queryClient.invalidateQueries({
        queryKey: ["messages", message.sender_id, message.conversation_id],
      });
      queryClient.invalidateQueries({
        queryKey: ["conversations", message.sender_id],
      });
    },
    onError: () => showErrorToast(),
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
    onMutate: () => ["messages", account?.id, conversationId],
    onSuccess: (_, __, queryKey) =>
    {
      queryClient.invalidateQueries({ queryKey });
    },
    onError: () => showErrorToast(),
  });
}
