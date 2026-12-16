import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  AccountCreate,
  AccountRead,
  AccountsService,
  AccountUpdate,
  PasswordChange,
} from "../client";
import { createAccountMutation } from "../client/@tanstack/react-query.gen";
import { data } from "react-router";
import useCustomToast from "./useCustomToast";

export const createAccountMutationKey = ["create-account"] as const;

export function useCreateAccount() {
  const { showSuccessToast, showErrorToast } = useCustomToast();
  const r = useMutation({
    mutationKey: createAccountMutationKey,
    mutationFn: async (data: AccountCreate) => {
      return AccountsService.createAccount({
        body: data,
      });
    },
    onSuccess: (data) => {
      showSuccessToast();
    },
    onError: () => showErrorToast(),
  });
  return r;
}

export function useCurrentAccount() {
  return useQuery({
    queryKey: ["user"],
    queryFn: async () => {
      const result = await AccountsService.readCurrentAccount({
        throwOnError: false,
      });
      if (result.response?.status == 401) {
        return null;
      }
      if (result.error !== undefined) {
        throw result.error;
      }
      return result.data;
    },
	staleTime:Infinity
  });
}

export function useDeleteAccount() {
  const queryClient = useQueryClient();
  const { showSuccessToast, showErrorToast } = useCustomToast();
  return useMutation({
    mutationFn: (account_id: number) => {
      return AccountsService.deleteAccount({
        path: {
          account_id,
        },
        throwOnError: true,
      });
    },
    onSuccess: () => {
      //   queryClient.invalidateQueries({ queryKey: [""] });
      queryClient.resetQueries();
	  queryClient.invalidateQueries({queryKey:["user"]})
      showSuccessToast();
    },
    onError: () => showErrorToast(),
  });
}

export function useUpdateEmail() {
  const { showSuccessToast, showErrorToast } = useCustomToast();
  const queryClient = useQueryClient();
  const id: number = queryClient.getQueryData<AccountRead>(["user"]).id;
  return useMutation({
    mutationFn: (data: AccountUpdate) => {
      return AccountsService.updateAccount({
        body: data,
        path: {
          account_id: id,
        },
      });
    },
    onSuccess: (result) => {
		queryClient.setQueryData(["user"], ()=>{
			return result.data
		})
		showSuccessToast()
	},
    onError: () => showErrorToast(),
  });
}

export function useUpdatePassword() {
  const { showSuccessToast, showErrorToast } = useCustomToast();
  const queryClient = useQueryClient();
  const id: number = queryClient.getQueryData<AccountRead>(["user"]).id;
  return useMutation({
    mutationFn: (data: PasswordChange) => {
      return AccountsService.changePassword({
        body: {
          ...data,
        },
        path: {
          account_id: id,
        },
      });
    },
    onSuccess: () => showSuccessToast(),
    onError: () => showErrorToast(),
  });
}
