import Bowser from "bowser";
import TopHeader from "../../../components/layout/TopHeader";
import { useTranslation } from "react-i18next";
import { useActiveSessions, useCurrentSession, useRevokeSession } from "../../../hooks/sessions";

function deviceLabel(userAgent: string | null) {
    if (!userAgent?.trim()) return "";

    const { browser, os, platform } = Bowser.parse(userAgent);
    const browserName = [browser.name, browser.version?.split(".")[0]].filter(Boolean).join(" ");
    return [browserName, os.name, platform.model].filter(Boolean).join(" · ");
}

export default function ActiveSessions() {
    const { t } = useTranslation("settings");
    const sessions = useActiveSessions();
    const currentId = useCurrentSession().data?.id;
    const revoke = useRevokeSession();

    return (
        <>
            <TopHeader title={t("active_sessions")} isSettings={true} />
            {sessions.isLoading ? <p className="p-4">{t("loading")}</p> : sessions.isError ? <p className="p-4">{t("load_error")}</p> : sessions.data?.length === 0 ? <p className="p-4">{t("no_sessions")}</p> : sessions.data?.map(session => (
                <article key={session.id} className="p-4 border-b border-inherit">
                    <div className="flex justify-between gap-3 items-start">
                        <div className="min-w-0">
                            <h3 className="h3 break-words">{deviceLabel(session.user_agent) || t("unknown_device")}</h3>
                            <p className="text-sm text-ink-gray dark:text-ink-slate">{session.ip_address || t("unknown_ip")}</p>
                            <p className="text-sm text-ink-gray dark:text-ink-slate">{t("signed_in", { date: new Date(session.created_at).toLocaleString() })}</p>
                            {session.id === currentId && <span className="text-sm text-primary">{t("current_session")}</span>}
                        </div>
                        {currentId != null && session.id !== currentId && <button className="btn py-1 shrink-0" disabled={revoke.isPending} onClick={() => revoke.mutate(session.id)}>{t("revoke")}</button>}
                    </div>
                </article>
            ))}
            {revoke.isError && <p className="p-4 text-red-600">{t("action_error")}</p>}
        </>
    );
}
