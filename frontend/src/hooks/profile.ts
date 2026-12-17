import {
  queryOptions,
  useInfiniteQuery,
  useMutation,
  useQuery,
  useQueryClient,
} from "@tanstack/react-query";
import {
  AccountRead,
  ProfilesService,
  ProfileUpdate,
  UpdateProfileData,
} from "../client";
import { useRouteLoaderData } from "react-router";
import useCustomToast from "./useCustomToast";

export function useMyProfilePath() {
  const id = useRouteLoaderData<number>("layouts/AppLayout");
  if (id == null) throw new Error("Missing signed-in account ID");
  return `/profile/${id}`;
}

export function profileQuery(id: number) {
  return queryOptions({
    queryKey: ["profile", id],
    staleTime: 5 * 60_000,
    retry: false,
    queryFn: ({ signal }) => {
      return ProfilesService.getProfile({
        signal,
        throwOnError: true,
        path: {
          account_id: id,
        },
      });
    },
  });
}

export function useGetProfile(id: number) {
  return useQuery(profileQuery(id));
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
      void queryClient.invalidateQueries({ queryKey: profileQuery(id).queryKey });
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
