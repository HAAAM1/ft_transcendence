import { useMutation } from "@tanstack/react-query";
import { type FriendshipRead, FriendshipsService } from "../client";
import { queryClient } from "../queryClient";
import { profileQuery } from "./profile";
import useCustomToast from "./useCustomToast";

export default function useFriendRequestAction(request: FriendshipRead)
{
  const { showSuccessToast, showErrorToast } = useCustomToast();
  const sent = request.profile.friendship_direction === "sent";
  const accountId = sent ? request.requester_id : request.addressee_id;

  return useMutation({
    mutationFn: async (action: "accept" | "decline" | "cancel") =>
    {
      const path = { friendship_id: request.id };
      if (action === "accept")
      {
        await FriendshipsService.acceptFriendRequest({ path, throwOnError: true });
        return;
      }

      await FriendshipsService.deleteFriendship({
        path,
        query: { pending_only: true },
        throwOnError: true,
      });
    },

    onSuccess: (_, action) =>
    {
      const requests = sent ? "sentFriendRequests" : "receivedFriendRequests";
      queryClient.invalidateQueries({ queryKey: [requests, accountId] });
      queryClient.invalidateQueries({ queryKey: ["searchFriendRequests", accountId] });
      queryClient.invalidateQueries({ queryKey: profileQuery(request.profile.account_id).queryKey });
      if (action === "accept")
      {
        queryClient.invalidateQueries({ queryKey: ["friends", accountId] });
        queryClient.invalidateQueries({ queryKey: profileQuery(accountId).queryKey });
      }
      showSuccessToast();
    },

    onError: () => showErrorToast(),
  });
}
