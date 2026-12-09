import SearchBar from "../components/ui/SearchBar";
import TopHeader from "../components/layout/TopHeader";
import { Routes, Route } from 'react-router-dom';
import UpdateProfile from "../features/settings/components/UpdateProfile";
import { useLocation } from 'react-router-dom';
import EditAvatar from "../features/settings/components/EditAvatar";
import UpdateEmail from "../features/settings/components/UpdateEmail";
import Avatar from "../components/ui/Avatar";
import { useTranslation } from "react-i18next";
import { Link } from 'react-router-dom';
import { CaretRightIcon as CaretRight, EnvelopeSimpleIcon as EnvelopeSimple, KeyIcon as Key, GlobeIcon as Globe, LaptopIcon as Laptop } from "@phosphor-icons/react";
import UpdatePassword from "../features/settings/components/UpdatePassword";
import LanguageSwitcher, { languages } from "../features/settings/components/LanguageSwitcher";
import { useState } from 'react';

interface Language {
    code: string;
    label: string;
}

function Settings() {
    const { pathname } = useLocation();
    const [language, setLanguage] = useState('en');
    const { t } = useTranslation("settings")
    const sections = [
        { icon: Avatar, title: t("update_profile"), subtitle: "Alex", path: "profile" },
        { icon: EnvelopeSimple, title: t("email"), subtitle: "alex.morgan@westbridge.school", path: "email" },
        { icon: Key, title: t("password"), subtitle: t("change_password"), path: "password" },
        { icon: Globe, title: t("languages"), subtitle: languages.find(lang => lang.code === language)?.label, path: "language" },
        { icon: Laptop, title: t("active_sessions"), subtitle: `0  ${t("devices_count")}`, path: "sessions" } // 0 need to replaced later to be dynamic
    ]

    const handleLanguageChange = (newLang: string) => {
        setLanguage(newLang);
        document.documentElement.lang = newLang;
        // document.documentElement.dir = newLang === 'ar' ? 'rtl' : 'ltr';
    };

    return (
        <>
            <section tabIndex={0} className="w-full sm:w-150 max-w-full border-x border-rule-light dark:border-rule-dim">
                {pathname === "/settings" ?
                    <>
                        <TopHeader title={t("title")} />
                        {sections.map((item, index) => (
                            <section key={index} className="border-inherit">
                                <Link to={item.path} className="block p-4 pill rounded-none border-b border-inherit">
                                    <div className="flex w-full items-center gap-3">
                                        <div className="flex justify-center min-w-12">
                                            {item.path === "profile" ?
                                                <item.icon size={48} />
                                                :
                                                <item.icon size={30} />
                                            }
                                        </div>
                                        <div className="min-w-0 flex-1">
                                            <h3 className="h3">{item.title}</h3>
                                            <span className="h6 block mt-1 text-ink-gray dark:text-ink-slate truncate">{item.subtitle}</span>
                                        </div>
                                        <CaretRight aria-hidden="true" weight="bold" size={12} className="rtl:rotate-180" />
                                    </div>
                                </Link>
                            </section>
                        ))}
                    </>
                    :
                    <Routes>
                        <Route path="profile" element={<UpdateProfile />} />
                        <Route path="profile/avatar" element={<EditAvatar />} />
                        <Route path="email" element={<UpdateEmail />} />
                        <Route path="password" element={<UpdatePassword />} />
                        <Route path="language" element={<LanguageSwitcher value={language} onChange={handleLanguageChange} />} />
                    </Routes>
                }
            </section>
            <SearchBar />
        </>
    );
}

export default Settings;
