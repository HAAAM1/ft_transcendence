import { useMutation, useQueryClient } from "@tanstack/react-query";
import { SessionCreate, SessionsService } from "../client";
import { useNavigate } from "react-router";

export function useLogin()
{
  const queryClient = useQueryClient();
  const navigate = useNavigate();
  return useMutation({
    mutationFn: (credential: SessionCreate) =>
    {
      return SessionsService.createSessionRoute({
        body: credential,
        credentials: "include",
        throwOnError: true,
      });
    },
    onSuccess: () =>
    {
      navigate("/home", { replace: true });
      queryClient.invalidateQueries({ queryKey: ["user"] });
    },
  });
}

export function useLogout()
{
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: () =>
    {
      return SessionsService.deleteCurrentSession({
        credentials: "include",
        throwOnError: true,
      });
    },
    onSuccess: () =>
    {
      queryClient.clear();
      navigate("/login", { replace: true });
    },
  });
}
