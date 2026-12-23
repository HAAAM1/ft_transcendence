import { useEffect } from "react";
import { useUploadProgress } from "./useUploadProgress";
import { api } from "../api";
import {
  queryOptions,
  useInfiniteQuery,
  useMutation,
  useQuery,
  useQueryClient,
} from "@tanstack/react-query";
import {
  AccountRead,
  type BodyUpdateAvatar,
  type ProfileRead,
  ProfilesService,
  ProfileUpdate,
} from "../client";
import { useNavigate, useRouteLoaderData } from "react-router";
import useCustomToast from "./useCustomToast";
import { NoCurrentAccountError, useCurrentAccount } from "./accounts";
import { accountKeys } from "./keys";

export function useMyProfilePath()
{
  const id = useRouteLoaderData<number>("layouts/AppLayout");
  if (id == null)
  {
    throw new Error("Missing signed-in account ID");
  }
  return `/profile/${id}`;
}

export function profileQuery(id: number)
{
  return queryOptions({
    queryKey: ["profile", id],
    staleTime: 5 * 60_000,
    retry: false,
    queryFn: ({ signal }) =>
    {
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

export function useGetProfile(id: number)
{
  return useQuery(profileQuery(id));
}

export function useRecordProfileVisit(profileId: number, viewerId: number | undefined)
{
  useEffect(() =>
  {
    if (!viewerId || viewerId === profileId)
    {
      return;
    }

    void ProfilesService.recordProfileVisit({
      path: { account_id: profileId },
      throwOnError: false,
    });
  }, [profileId, viewerId]);
}

export function useUpdateProfile()
{
  const queryClient = useQueryClient();
  const { showSuccessToast } = useCustomToast();
  const navigate = useNavigate();
  return useMutation({
    mutationFn: (data: ProfileUpdate) =>
    {
      const id = queryClient.getQueryData<AccountRead>(accountKeys.current)?.id;
      if (id === undefined)
      {
        throw new NoCurrentAccountError();
      }
      return ProfilesService.updateProfile({
        throwOnError: true,
        body: {
          ...data,
        },
        path: {
          account_id: id,
        },
      });
    },
    onSuccess: ({ data: profile }) =>
    {
      void queryClient.invalidateQueries({ queryKey: profileQuery(profile.account_id).queryKey });
      queryClient.setQueryData<AccountRead>(accountKeys.current, (oldData) =>
      {
        if (oldData?.id !== profile.account_id)
        {
          return oldData;
        }
        return { ...oldData, profile };
      });
      showSuccessToast();
    },
    onError: (error) =>
    {
      if (error instanceof NoCurrentAccountError)
      {
        navigate("/login");
        return;
      }
    },
  });
}

export function useGetProfiles(q: string, limit: number = 100)
{
  return useInfiniteQuery({
    queryKey: ["profiles", q, limit],
    queryFn: async ({ pageParam }) =>
    {
      const { data } = await ProfilesService.searchProfiles({
        throwOnError: true,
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

export function useUpdateAvatar()
{
  const { data: account } = useCurrentAccount();
  const { showSuccessToast } = useCustomToast();
  const queryClient = useQueryClient();
  const { progress, onUploadProgress, resetProgress } = useUploadProgress();
  const mutation = useMutation({
    onMutate: resetProgress,
    mutationFn: async ({
      data,
      signal,
    }: {
      data: BodyUpdateAvatar;
      signal?: AbortSignal;
    }) =>
    {
      if (!account)
      {
        throw new NoCurrentAccountError();
      }

      const result = await api.putForm<ProfileRead>(`/accounts/${account.id}/profiles/avatar`, data, {
        signal,
        onUploadProgress,
      });
      return result.data;
    },
    onSuccess: (profile) =>
    {
      queryClient.setQueryData<AccountRead>(accountKeys.current, (oldData) =>
      {
        if (oldData?.id !== profile.account_id)
        {
          return oldData;
        }
        return { ...oldData, profile };
      });
      void queryClient.invalidateQueries({ queryKey: profileQuery(profile.account_id).queryKey });
      showSuccessToast();
    },
  });

  const uploadProgress = mutation.isPending ? progress : null;
  return { ...mutation, uploadProgress };
}
