import Friend from "./Friend";
import SearchBar from "./SearchBar";
import TopHeader from "./TopHeader";
import FriendRequest from "./FriendRequest"
import SentRequest from "./SentRequest";
import { useState } from 'react';
import { useTranslation } from "react-i18next";

function Friends() {
    const [id, setId] = useState(0);
    const SECTIONS = [Friend, FriendRequest, SentRequest];
    const ActiveSection = SECTIONS[id];
    const {t} = useTranslation('friends')
    return (
        <>
            <section tabIndex={0} className="w-full sm:w-150 max-w-full  border-x border-rule-light dark:border-rule-dim">
                <TopHeader title={"Friends"} menuItems={[t("friends"), t("requests"), t("sent")]} onSetId={setId} id={id} />
                <ActiveSection />
            </section>
            <SearchBar />
        </>
    );
}

export default Friends;
