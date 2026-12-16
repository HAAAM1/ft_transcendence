import Friend from "../features/friends/components/Friend";
import SearchBar from "../components/ui/SearchBar";
import TopHeader from "../components/layout/TopHeader";
import FriendRequest from "../features/friends/components/FriendRequest"
import SentRequest from "../features/friends/components/SentRequest";
import { useState } from 'react';
import { useTranslation } from "react-i18next";
import NavMenu from "../components/layout/NavMenu";
import MobileNavTrigger from "../components/layout/MobileNavTrigger";

function Friends() {
    const [id, setId] = useState(0);
    const SECTIONS = [Friend, FriendRequest, SentRequest];
    const ActiveSection = SECTIONS[id];
    const { t } = useTranslation('friends')
    const menuItems = [t("friends"), t("requests"), t("sent")];

    return (
        <>
            <section tabIndex={0} className="w-full sm:w-150 max-w-full  border-x border-rule-light dark:border-rule-dim">
                <TopHeader title={t("friends")} menuItems={menuItems} onSetId={setId} id={id} />
                <ActiveSection />
            </section>
            <SearchBar />
        </>
    );
}

export default Friends;
