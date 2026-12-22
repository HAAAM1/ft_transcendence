import { useState, type FormEvent } from "react";
import TopHeader from "../../../components/layout/TopHeader";
import { useTranslation } from "react-i18next";
import { useApiKeys, useCreateApiKey, useRevokeApiKey } from "../../../hooks/apiKeys";
import { PublicApiService } from "../../../client";

export default function PublicApis() {
    const { t } = useTranslation("settings");
    const keys = useApiKeys();
    const createKey = useCreateApiKey();
    const revokeKey = useRevokeApiKey();
    const [name, setName] = useState("");
    const [apiKey, setApiKey] = useState("");
    const [resource, setResource] = useState("posts");
    const [result, setResult] = useState("");
    const [fetchError, setFetchError] = useState(false);

    function create(event: FormEvent<HTMLFormElement>) {
        event.preventDefault();
        createKey.mutate({ name: name.trim() }, { onSuccess: ({ data }) => { setName(""); setApiKey(data.api_key); } });
    }

    async function fetchPublicData() {
        setResult("");
        setFetchError(false);
        try {
            const response = resource === "posts"
                ? await PublicApiService.listPosts({ headers: { "X-API-Key": apiKey }, throwOnError: true })
                : await PublicApiService.listSocieties({ headers: { "X-API-Key": apiKey }, throwOnError: true });
            setResult(JSON.stringify(response.data, null, 2));
        } catch {
            setFetchError(true);
        }
    }

    return (
        <>
            <TopHeader title={t("public_apis")} isSettings={true} />
            <div className="p-4">
                <h3 className="h3">{t("api_keys")}</h3>
                <p className="mt-1 text-sm text-ink-gray dark:text-ink-slate">{t("api_key_info")}</p>
                <form className="mt-3 flex gap-2" onSubmit={create}>
                    <input className="input min-w-0" value={name} onChange={event => setName(event.target.value)} maxLength={50} placeholder={t("api_key_name")} />
                    <button className="btn py-2 shrink-0" disabled={!name.trim() || createKey.isPending}>{t("create_key")}</button>
                </form>
                {createKey.data && <div className="mt-3 rounded-lg border border-primary p-3">
                    <p className="text-sm">{t("copy_key_now")}</p>
                    <code className="block break-all mt-2">{createKey.data.data.api_key}</code>
                </div>}
                {(createKey.isError || revokeKey.isError) && <p className="mt-3 text-red-600">{t("action_error")}</p>}
                {keys.isLoading ? <p className="mt-4">{t("loading")}</p> : keys.isError ? <p className="mt-4">{t("load_error")}</p> : keys.data?.length === 0 ? <p className="mt-4">{t("no_api_keys")}</p> : keys.data?.map(key => (
                    <div key={key.id} className="flex items-center justify-between gap-3 border-b border-inherit py-3">
                        <div className="min-w-0"><strong>{key.name}</strong><p className="text-sm text-ink-gray dark:text-ink-slate">{new Date(key.created_at).toLocaleDateString()}</p></div>
                        <button className="btn py-1 shrink-0" disabled={revokeKey.isPending} onClick={() => revokeKey.mutate(key.id)}>{t("revoke")}</button>
                    </div>
                ))}
            </div>
            <div className="p-4 border-t border-inherit">
                <h3 className="h3">{t("public_endpoints")}</h3>
                <p className="text-sm mt-1 text-ink-gray dark:text-ink-slate">{t("api_auth_info")}</p>
                <div className="mt-4">
                    <h4 className="font-bold">{t("fetch_public_data")}</h4>
                    <input className="input mt-2" type="password" value={apiKey} onChange={event => setApiKey(event.target.value)} placeholder="X-API-Key" autoComplete="off" />
                    <div className="flex gap-2 mt-2">
                        <select className="input min-w-0" value={resource} onChange={event => setResource(event.target.value)}>
                            <option value="posts">{t("posts")}</option>
                            <option value="societies">{t("societies")}</option>
                        </select>
                        <button className="btn py-2 shrink-0" disabled={!apiKey.trim()} onClick={fetchPublicData}>{t("fetch")}</button>
                    </div>
                    {fetchError && <p className="form-err-msg">{t("fetch_error")}</p>}
                    {result && <pre className="mt-3 max-h-80 overflow-auto rounded-lg bg-light-hover dark:bg-dark-hover p-3 text-xs whitespace-pre-wrap break-words">{result}</pre>}
                </div>
                <ul className="mt-3 space-y-2 text-sm">
                    <li><code>GET /api/v1/posts</code></li>
                    <li><code>GET, PUT, DELETE /api/v1/posts/{"{post_id}"}</code></li>
                    <li><code>POST /api/v1/posts</code></li>
                    <li><code>GET /api/v1/societies</code> · <code>GET /api/v1/me/societies</code></li>
                    <li><code>POST /api/v1/societies</code> · <code>GET, PUT, DELETE /api/v1/societies/{"{society_id}"}</code></li>
                    <li><code>GET /api/v1/societies/{"{society_id}"}/members</code></li>
                    <li><code>GET, POST /api/v1/societies/{"{society_id}"}/posts</code></li>
                    <li><code>PUT, DELETE /api/v1/societies/{"{society_id}"}/posts/{"{post_id}"}</code></li>
                </ul>
            </div>
        </>
    );
}
