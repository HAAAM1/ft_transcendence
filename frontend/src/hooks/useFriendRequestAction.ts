import { useMutation } from "@tanstack/react-query";
import { type ProfileRead, FriendshipsService } from "../client";
import { queryClient } from "../queryClient";
import { useCurrentAccount } from "./accounts";
import { postKeys } from "./keys";
import { profileQuery } from "./profile";
import useCustomToast from "./useCustomToast";

export default function useFriendRequestAction(friendshipId: number, profile: ProfileRead)
{
  const { showSuccessToast, showErrorToast } = useCustomToast();
  const sent = profile.friendship_direction === "sent";
  const { data: account } = useCurrentAccount();

  return useMutation({
    mutationFn: async (action: "accept" | "decline" | "cancel") =>
    {
      const path = { friendship_id: friendshipId };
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
      const accountId = account?.id;
      if (accountId == null)
      {
        return;
      }
      queryClient.invalidateQueries({ queryKey: ["notifications", accountId] });
      const requests = sent ? "sentFriendRequests" : "receivedFriendRequests";
      queryClient.invalidateQueries({ queryKey: [requests, accountId] });
      queryClient.invalidateQueries({ queryKey: ["searchFriendRequests", accountId] });
      queryClient.invalidateQueries({ queryKey: profileQuery(profile.account_id).queryKey });
      if (action === "accept")
      {
        queryClient.invalidateQueries({ queryKey: ["friends", accountId] });
        queryClient.invalidateQueries({ queryKey: postKeys.friends });
        queryClient.invalidateQueries({ queryKey: profileQuery(accountId).queryKey });
      }
      showSuccessToast();
    },

    onError: () => showErrorToast(),
  });
}
