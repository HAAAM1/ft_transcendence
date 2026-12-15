import { useMutation, useQuery } from "@tanstack/react-query";
import { AccountCreate, AccountsService } from "../client";
import { createAccountMutation } from "../client/@tanstack/react-query.gen";
import { data } from "react-router";

export function useCreateAccount() {
  const r = useMutation({
    mutationFn: (data: AccountCreate) => {
      return AccountsService.createAccount({ body: data });
    },
    onSuccess: (data) => {
      console.log("data", data);
    },
  });
  return r;
}

export function useCurrentAccount()
{
	return useQuery({
		queryKey : ["current_account"],
		queryFn : ()=>{
			return AccountsService.readCurrentAccount()
		}
	})
}