import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ApiKeysService, type ApiKeyCreate } from "../client";

export function useApiKeys() {
    return useQuery({
        queryKey: ["api-keys"],
        queryFn: async () => (await ApiKeysService.listApiKeysRoute({ throwOnError: true })).data,
    });
}

export function useCreateApiKey() {
    const queryClient = useQueryClient();
    return useMutation({
        mutationFn: (data: ApiKeyCreate) => ApiKeysService.createApiKeyRoute({ body: data, throwOnError: true }),
        onSuccess: () => queryClient.invalidateQueries({ queryKey: ["api-keys"] }),
    });
}

export function useRevokeApiKey() {
    const queryClient = useQueryClient();
    return useMutation({
        mutationFn: (keyId: number) => ApiKeysService.revokeApiKeyRoute({ path: { key_id: keyId }, throwOnError: true }),
        onSuccess: () => queryClient.invalidateQueries({ queryKey: ["api-keys"] }),
    });
}
