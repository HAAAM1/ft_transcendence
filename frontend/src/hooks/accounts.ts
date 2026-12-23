import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  AccountCreate,
  AccountRead,
  AccountsService,
  AccountUpdate,
  PasswordChange,
} from "../client";
import { useNavigate } from "react-router";
import useCustomToast from "./useCustomToast";
import { accountKeys } from "./keys";

export class NoCurrentAccountError extends Error
{
  constructor()
  {
    super();
  }
}

export function useCreateAccount(onError?: (error: unknown) => void)
{
  const { showSuccessToast, showErrorToast } = useCustomToast();

  return useMutation({
    mutationFn: (data: AccountCreate) =>
    {
      return AccountsService.createAccount({
        body: data,
      });
    },
    onSuccess: () =>
    {
      showSuccessToast();
    },
    onError: onError ?? (() => showErrorToast()),
  });
}

export function useCurrentAccount()
{
  return useQuery({
    queryKey: accountKeys.current,
    queryFn: async () =>
    {
      const result = await AccountsService.readCurrentAccount({
        throwOnError: true,
      });
      return result.data;
    },
  });
}

export function useDeleteAccount()
{
  const queryClient = useQueryClient();
  const { showSuccessToast, showErrorToast } = useCustomToast();
  const { data: account } = useCurrentAccount();
  const navigate = useNavigate();

  return useMutation({
    mutationFn: ({
      account_id,
      password,
    }: {
      account_id: number;
      password: string;
    }) =>
    {
      return AccountsService.deleteAccount({
        throwOnError: true,
        path: {
          account_id,
        },
        body: { password },
      });
    },

    onSuccess: (_, _variables) =>
    {
      const id = account?.id;
      if (id === undefined || id === null)
      {
        return;
      }

      showSuccessToast();
      if (account.id != _variables.account_id)
      {
        queryClient.invalidateQueries({ queryKey: accountKeys.all });
        return ;
      }

      queryClient.clear();
      navigate("/login", { replace: true });
    },

    onError: () => showErrorToast(),
  });
}

export function useUpdateEmail(onError: (error: unknown) => void)
{
  const { showSuccessToast } = useCustomToast();
  const queryClient = useQueryClient();
  const navigate = useNavigate();
  const { data: currentAccount } = useCurrentAccount();

  return useMutation({
    mutationFn: (data: AccountUpdate) =>
    {
      if (!currentAccount)
      {
        throw new NoCurrentAccountError();
      }

      return AccountsService.updateAccount({
        body: data,
        path: {
          account_id: currentAccount.id,
        },
      });
    },

    onSuccess: (result) =>
    {
      queryClient.setQueryData(accountKeys.current, result.data);
      showSuccessToast();
    },

    onError: (error) =>
    {
      if (error instanceof NoCurrentAccountError)
      {
        navigate("/login");
        return;
      }
      onError(error);
    },
  });
}

export function useUpdatePassword(onError: (error: unknown) => void)
{
  const { showSuccessToast } = useCustomToast();
  const queryClient = useQueryClient();
  const navigate = useNavigate();

  return useMutation({
    mutationFn: (data: PasswordChange) =>
    {
      const id: number | undefined = queryClient.getQueryData<AccountRead>(
        accountKeys.current,
      )?.id;
      if (id === undefined)
      {
        throw new NoCurrentAccountError();
      }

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
    onError: (error) =>
    {
      if (error instanceof NoCurrentAccountError)
      {
        navigate("/login");
        return;
      }

      onError(error);
    },
  });
}
