import {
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
  });
}

export function useGetProfiles(q: string, limit: number = 100) {
  return useInfiniteQuery({
    queryKey: ["profiles", q, limit],
    queryFn: ({ pageParam }) => {
      return ProfilesService.searchProfiles({
        query: {
          q,
          limit,
          cursor: pageParam,
        },
      });
    },
    getNextPageParam: (lastpage) => lastpage.data.cursor,
    initialPageParam: 0,
  });
}
