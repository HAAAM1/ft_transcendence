import { useMutation, useQueryClient } from "@tanstack/react-query";
import { createSessionRouteMutation } from "../client/@tanstack/react-query.gen";
import { SessionCreate, SessionsService } from "../client";
import { client } from "../client/client.gen";
import useCustomToast from "./useCustomToast";
import { useNavigate } from "react-router";

export function useLogin() {
  const queryClient = useQueryClient();
  const navigate = useNavigate()
  return useMutation({
    mutationFn: (credential: SessionCreate) => {
      return SessionsService.createSessionRoute({
        body: credential,
        credentials: "include",
        throwOnError: true,
      });
    },
    onSuccess: () => {
		navigate("/")
      queryClient.invalidateQueries({ queryKey: ["user"] });
    },
  });
}

export function useLogout() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: () => {
      return SessionsService.deleteCurrentSession({
        credentials: "include",
        throwOnError: true,
      });
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["user"] });
    },
  });
}
