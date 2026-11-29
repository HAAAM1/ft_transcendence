import { faBell } from "@fortawesome/free-solid-svg-icons";
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import TopHeader from "./TopHeader";
import Avatar from "./Avatar";
import SearchBar from "./SearchBar";

function Notification() {
    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 border-x border-rule-light dark:border-rule-dim overflow-hidden">
                <TopHeader />
                <article tabIndex={0} className="flex py-2 px-5 bg-card-light dark:bg-card-dim border-b border-inherit dark:border-inherit">
                    <FontAwesomeIcon icon={faBell} size="xl" className="text-primary pt-2 pe-2" />
                    <div className="flex flex-col overflow-hidden">
                        <div className="pb-2">
                            <Avatar />
                        </div>
                        <div className="flex">
                            <span className="shrink-0 whitespace-pre">New post notifications for </span>
                            <div className="flex min-w-0">
                                <a href="#" className="truncate max-w-4/5">Account Name</a>
                                <span className="text-ink-gray dark:text-ink-slate whitespace-nowrap"> . 1h</span>
                            </div>
                        </div>
                    </div>
                </article>
            </div>
            <SearchBar />
        </>
    );
}

export default Notification;