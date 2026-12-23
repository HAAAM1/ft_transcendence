import { NAME_MAX_CHARS, textLength } from "../../../textLimits";
import { errorDetail } from "../../../api";
import { useState, type FormEvent } from "react";
import { ArrowSquareOutIcon, CheckCircleIcon, CopyIcon, KeyIcon, PlusIcon } from "@phosphor-icons/react";
import { useTranslation } from "react-i18next";
import { toast } from "sonner";
import TopHeader from "../../../components/layout/TopHeader";
import { useApiKeys, useCreateApiKey, useRevokeApiKey } from "../../../hooks/apiKeys";

export default function PublicApis() {
    const { t, i18n } = useTranslation("settings");
    const keys = useApiKeys();
    const createKey = useCreateApiKey();
    const revokeKey = useRevokeApiKey();
    const [name, setName] = useState("");
    const nameTooLong = textLength(name) > NAME_MAX_CHARS;
    const detail = errorDetail(createKey.error);
    let createError = t("action_error");
    if (detail === "API key name already exists") createError = t("key_name_taken");
    if (detail?.startsWith("Maximum number of API keys")) createError = t("key_limit");
    const created = createKey.data?.data;

    function create(event: FormEvent<HTMLFormElement>) {
        event.preventDefault();
        if (!name.trim() || nameTooLong || createKey.isPending) return;
        createKey.mutate({ name: name.trim() }, { onSuccess: () => setName("") });
    }

    async function copyKey() {
        if (!created) return;
        try {
            await navigator.clipboard.writeText(created.api_key);
            toast.success(t("key_copied"));
        } catch {
            toast.error(t("copy_error"));
        }
    }

    function revoke(id: number) {
        revokeKey.mutate(id, {
            onSuccess: () => {
                if (created?.id === id) createKey.reset();
            },
        });
    }

    return (
        <>
            <TopHeader title={t("api_keys")} isSettings />
            <div className="space-y-7 break-normal p-4 sm:p-6">
                <section className="card bg-linear-to-br from-primary/8 to-transparent p-4 sm:p-5">
                    <div className="flex items-start gap-3">
                        <div className="grid size-11 shrink-0 place-items-center rounded-full bg-primary/10 text-primary-text dark:text-primary">
                            {created ? <CheckCircleIcon size={26} weight="fill" /> : <KeyIcon size={26} weight="duotone" />}
                        </div>
                        <div className="min-w-0">
                            <h3 className="h3 wrap-anywhere">{created ? t("key_created", { name: created.name }) : t("new_key")}</h3>
                            <p className="mt-1 text-sm text-ink-gray dark:text-ink-slate">
                                {created ? t("copy_key_now") : t("api_key_info")}
                            </p>
                        </div>
                    </div>
                    {created ? (
                        <div className="mt-5">
                            <code dir="ltr" className="block select-all break-all rounded-xl border border-rule-light bg-light-bg p-3 text-sm dark:border-rule-dim dark:bg-dark-bg">
                                {created.api_key}
                            </code>
                            <div className="mt-3 flex items-center justify-end gap-2">
                                <button className="pill font-semibold" onClick={() => createKey.reset()}>{t("done")}</button>
                                <button className="btn flex items-center gap-2 py-2" onClick={copyKey}>
                                    <CopyIcon size={18} weight="bold" />{t("copy_key")}
                                </button>
                            </div>
                        </div>
                    ) : (
                        <form className="mt-5" onSubmit={create}>
                            <label htmlFor="key-name" className="h6">{t("api_key_name")}</label>
                            <div className="mt-2 flex flex-col gap-3 sm:flex-row">
                                <input id="key-name" value={name} readOnly={createKey.isPending}
                                    onChange={event => {
                                        if (createKey.isError) createKey.reset();
                                        setName(event.target.value);
                                    }}
                                    required aria-invalid={nameTooLong} autoComplete="off" placeholder={t("key_example")}
                                    className="min-w-0 flex-1 rounded-xl border border-rule-light bg-light-bg px-3 py-2.5 outline-none placeholder:text-ink-gray focus:border-primary focus:ring-2 focus:ring-primary/25 dark:border-rule-dim dark:bg-dark-bg dark:placeholder:text-ink-slate" />
                                <button type="submit" disabled={!name.trim() || nameTooLong || createKey.isPending}
                                    className="btn flex shrink-0 items-center justify-center gap-2 py-2 disabled:cursor-not-allowed disabled:opacity-60">
                                    <PlusIcon size={18} weight="bold" />
                                    {createKey.isPending ? t("loading") : t("create_key")}
                                </button>
                            </div>
                            {nameTooLong && <p role="alert" className="err-msg">{t("key_too_long")}</p>}
                            {createKey.isError && <p role="alert" className="mt-3 text-sm text-red-600 dark:text-red-400">{createError}</p>}
                        </form>
                    )}
                    <p className="mt-5 text-sm text-ink-gray dark:text-ink-slate">{t("api_docs_intro")}</p>
                    <div className="mt-2 flex flex-wrap items-center gap-x-4 gap-y-2 text-sm">
                        <span className="font-medium">{t("api_docs")}</span>
                        <a className="link inline-flex items-center gap-1" href="/api/v1/docs" target="_blank" rel="noopener noreferrer">
                            Swagger UI <ArrowSquareOutIcon size={16} aria-hidden="true" />
                        </a>
                        <a className="link inline-flex items-center gap-1" href="/api/v1/redoc" target="_blank" rel="noopener noreferrer">
                            ReDoc <ArrowSquareOutIcon size={16} aria-hidden="true" />
                        </a>
                    </div>
                </section>

                <section>
                    <h3 className="h4 flex items-center gap-2">
                        {t("active_keys")}
                        {keys.data && <span className="rounded-full bg-card-light px-2 py-0.5 text-sm text-ink-gray dark:bg-card-dim dark:text-ink-slate">{keys.data?.length}</span>}
                    </h3>
                    {keys.isLoading && <p role="status" className="mt-4">{t("loading")}</p>}
                    {keys.isError && <p role="alert" className="mt-4">{t("load_error")}</p>}
                    {keys.data?.length === 0 && (
                        <p className="mt-3 rounded-xl border border-dashed border-rule-light p-6 text-center text-sm text-ink-gray dark:border-rule-dim dark:text-ink-slate">
                            {t("no_api_keys")}
                        </p>
                    )}
                    <ul className="mt-1 divide-y divide-rule-light dark:divide-rule-dim">
                        {keys.data?.map(key => (
                            <li key={key.id} className="flex items-center gap-3 py-4">
                                <KeyIcon size={22} className="shrink-0 text-ink-gray dark:text-ink-slate" />
                                <div className="min-w-0 flex-1">
                                    <h4 className="h5 wrap-anywhere">{key.name}</h4>
                                    <p className="mt-1 text-sm text-ink-gray dark:text-ink-slate">
                                        {t("created_on", { date: new Date(key.created_at).toLocaleDateString(i18n.language, { dateStyle: "medium" }) })}
                                    </p>
                                </div>
                                <button className="pill shrink-0 px-3 text-sm font-semibold text-red-600 hover:bg-red-500/10 disabled:opacity-50 dark:text-red-400"
                                    disabled={revokeKey.isPending} onClick={() => revoke(key.id)}>
                                    {t("revoke")}<span className="sr-only"> {key.name}</span>
                                </button>
                            </li>
                        ))}
                    </ul>
                    {revokeKey.isError && <p role="alert" className="text-sm text-red-600 dark:text-red-400">{t("action_error")}</p>}
                </section>
            </div>
        </>
    );
}
