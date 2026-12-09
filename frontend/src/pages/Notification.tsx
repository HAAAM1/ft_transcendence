import TopHeader from "../components/layout/TopHeader";
import NotificationItem from "../features/notifications/components/NotificationItem";
import SearchBar from "../components/ui/SearchBar";

function Notification() {
    return (
        <>
            <section tabIndex={0} className="w-full sm:w-150 max-w-full border-x border-rule-light dark:border-rule-dim">
                <TopHeader title={"Notification"}/>
                <ul className="border-inherit">
                    <NotificationItem accountName="Account Name" timeAgo="1h" />
                </ul>
            </section>
            <SearchBar />
        </>
    );
}

export default Notification;
