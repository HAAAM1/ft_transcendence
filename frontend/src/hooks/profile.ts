import { useEffect, useState } from "react";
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
  const { showErrorToast, showSuccessToast } = useCustomToast();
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
      showErrorToast();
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
  const { showErrorToast, showSuccessToast } = useCustomToast();
  const queryClient = useQueryClient();
  const [progress, setProgress] = useState(0);
  const mutation = useMutation({
    onMutate: () => setProgress(0),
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

      const form = new FormData();
      form.append("avatar", data.avatar);

      const result = await api.put<ProfileRead>(`/accounts/${account.id}/profiles/avatar`, form, {
        signal,
        onUploadProgress: ({ loaded, total }) =>
        {
          if (total)
          {
            setProgress(Math.floor(loaded * 100 / total));
          }
        },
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
    onError: () => showErrorToast(),
  });

  const uploadProgress = mutation.isPending ? progress : null;
  return { ...mutation, uploadProgress };
}
