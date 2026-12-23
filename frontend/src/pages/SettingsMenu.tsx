import { Link } from "react-router";
import TopHeader from "../components/layout/TopHeader";
import { CaretRightIcon as CaretRight, EnvelopeSimpleIcon as EnvelopeSimple, KeyIcon as Key, GlobeIcon as Globe, LaptopIcon as Laptop, ShieldCheckIcon, FileTextIcon, TrashIcon as Trash } from "@phosphor-icons/react";
import { languages } from "../features/settings/components/LanguageSwitcher";
import { useTranslation } from "react-i18next";
import Avatar from "../components/ui/Avatar";
import i18n from "../i18n";
import { useCurrentAccount } from "../hooks/accounts";
import { useActiveSessions } from "../hooks/sessions";


function SettingsMenu() {
    const { t } = useTranslation(["settings", "privacy", "terms"]);
    const {data} = useCurrentAccount();
    const sessions = useActiveSessions();
    const language = languages.find(lang => lang.code === i18n.language)?.label;
    const sections = [
        { icon: Avatar, title: t("update_profile"), subtitle: data?.profile?.display_name, path: "profile" },
        { icon: EnvelopeSimple, title: t("email"), subtitle: data?.email, path: "email" },
        { icon: Key, title: t("password"), subtitle: t("change_password"), path: "password" },
        { icon: Globe, title: t("languages"), subtitle: language, path: "language" },
        { icon: Laptop, title: t("active_sessions"), subtitle: `${sessions.data?.length ?? 0} ${t("devices_count")}`, path: "sessions" },
        { icon: Key, title: t("api_keys"), subtitle: t("manage_api_keys"), path: "apis" },
        { icon: ShieldCheckIcon, title: t("privacy:title"), subtitle: t("privacy:summary"), path: "/privacy" },
        { icon: FileTextIcon, title: t("terms:title"), subtitle: t("terms:summary"), path: "/terms" },
        { icon: Trash, title: t("delete_account"), subtitle: t("delete_account_info"), path: "delete" }
    ]

    return (
        <>
            <TopHeader title={t("title")} isSettings={true} />
            {sections.map((item, index) => (
                <section key={index} className="border-inherit">
                    <Link
                        to={item.path}
                        className="block p-4 pill rounded-none border-b border-inherit"
                    >
                        <div className="flex w-full items-center gap-3">
                            <div className="flex justify-center min-w-12">
                                {item.path === "profile" ? (
                                    <item.icon size={48} src={data?.profile?.avatar_url} />
                                ) : (
                                    <item.icon size={30} />
                                )}
                            </div>
                            <div className="min-w-0 flex-1">
                                <h3 className="h3">{item.title}</h3>
                                <span className="h6 block mt-1 text-ink-gray dark:text-ink-slate truncate">
                                    {item.subtitle}
                                </span>
                            </div>
                            <CaretRight
                                weight="bold"
                                size={12}
                                className="rtl:rotate-180"
                            />
                        </div>
                    </Link>
                </section>
            ))}
        </>
    );
}

export default SettingsMenu;
