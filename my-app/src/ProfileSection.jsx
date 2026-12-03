import Avatar from "./Avatar";
import { useTranslation } from "react-i18next";
import { Link } from 'react-router-dom';
import { CaretRight } from "@phosphor-icons/react";


function ProfileSection() {
    const {t} = useTranslation("profile_section")
    return (
        <section className="border-inherit">
            <Link to={"profile"} className="block p-5 pill rounded-none border-b border-inherit">
                <div className="flex w-full items-center gap-3">
                    <Avatar size={48} />
                    <div className="min-w-0 flex-1">
                        <h3 className="h3">{t("update_profile")}</h3>
                        <span className="h6 mt-1 text-ink-gray dark:text-ink-slate truncate">John Doe</span>
                    </div>
                    <CaretRight aria-hidden="true" weight="bold" size={12} className="rtl:rotate-180" />
                </div>
            </Link>
        </section>
    );
}

export default ProfileSection;