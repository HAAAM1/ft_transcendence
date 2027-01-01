import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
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
      navigate("/", { replace: true });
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

export function useActiveSessions()
{
  return useQuery({
    queryKey: ["sessions"],
    queryFn: async () =>
    {
      const response = await SessionsService.getSessions({ throwOnError: true });
      return response.data.sessions;
    },
  });
}

export function useCurrentSession()
{
  return useQuery({
    queryKey: ["current-session"],
    queryFn: async () =>
    {
      const response = await SessionsService.getCurrentSession({ throwOnError: true });
      return response.data;
    },
  });
}

export function useRevokeSession()
{
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (sessionId: number) => SessionsService.deleteSession({
      path: { session_id: sessionId },
      throwOnError: true,
    }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["sessions"] }),
  });
}
