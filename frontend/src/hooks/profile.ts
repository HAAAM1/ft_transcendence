import {
  useInfiniteQuery,
  useMutation,
  useQuery,
  useQueryClient,
} from "@tanstack/react-query";
import {
  AccountRead,
  BodyUpdateAvatar,
  ProfilesService,
  ProfileUpdate,
  UpdateAvatarData,
  UpdateProfileData,
} from "../client";
import useCustomToast from "./useCustomToast";
import { useCurrentAccount } from "./accounts";

export function useGetProfile(id: number) {
  return useQuery({
    queryKey: ["profile", id],
    queryFn: () => {
      return ProfilesService.getProfile({
        path: {
          account_id: id,
        },
      });
    },
  });
}

export function useUpdateProfile() {
  const queryClient = useQueryClient();
  const { showErrorToast, showSuccessToast } = useCustomToast();
  const id = queryClient.getQueryData<AccountRead>(["user"]).id;
  return useMutation({
    mutationFn: (data: ProfileUpdate) => {
      return ProfilesService.updateProfile({
        body: {
          ...data,
        },
        path: {
          account_id: id,
        },
      });
    },
    onSuccess: ({ data: profile }) => {
      queryClient.setQueryData<AccountRead>(["user"], (oldData) => {
        return { ...oldData, profile };
      });
      showSuccessToast();
    },
    onError: () => {
      showErrorToast();
    },
  });
}

export function useGetProfiles(q: string, limit: number = 100) {
  return useInfiniteQuery({
    queryKey: ["profiles", q, limit],
    queryFn: async ({ pageParam }) => {
      const { data } = await ProfilesService.searchProfiles({
        query: {
          q,
          limit,
          cursor: pageParam,
        },
      });
      return data;
    },
    select: (result) => result.pages.flatMap((page) => page.profiles),
    getNextPageParam: (lastpage) => lastpage.cursor,
    initialPageParam: 0,
  });
}

export function useUpdateAvatar() {
  const { data: account } = useCurrentAccount();
  const { showErrorToast, showSuccessToast } = useCustomToast();
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({
      data,
      signal,
    }: {
      data: BodyUpdateAvatar;
      signal?: AbortSignal;
    }) => {
      const result = await ProfilesService.updateAvatar({
        body: data,
        path: {
          account_id: account.id,
        },
		signal
      });
      return result.data;
    },
    onSuccess: (data) => {
      queryClient.setQueryData<AccountRead>(["user"], (oldData) => {
        return { ...oldData, profile: data };
      });
      showSuccessToast();
    },
    onError: () => showErrorToast(),
  });
}
