import { useMutation } from "@tanstack/react-query";
import { AccountCreate } from "../client";
import { createAccountMutation } from "../client/@tanstack/react-query.gen";

export function useCreateAccount()
{
	const r =  useMutation(createAccountMutation())
	return r
}