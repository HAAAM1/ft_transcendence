import Avatar from "./Avatar";
import TopHeader from "./TopHeader";
import { Link } from 'react-router-dom';
import { useTranslation } from "react-i18next";
import { CaretRight } from "@phosphor-icons/react";

function UpdateProfile() {

    const {t} = useTranslation("update_profile")
    return (
        <>
            <TopHeader title={"Update profile"} />
            <section tabIndex={0} className="border-inherit">
                <Link to={"avatar"} className="block p-5 pill rounded-none border-b border-inherit">
                    <div className="flex w-full items-center gap-3">
                    <Avatar size={48} />
                    <div className="min-w-0 flex-1">
                        <h3 className="h3">{t("edit_avatar")}</h3>
                    </div>
                    <CaretRight aria-hidden="true" weight="bold" size={12} className="rtl:rotate-180" />
                </div>
                </Link>
                <div>

                </div>
            </section>
        </>

    );
}

export default UpdateProfile;