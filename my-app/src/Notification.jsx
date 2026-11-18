import { faBell } from "@fortawesome/free-solid-svg-icons";
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import TopHeader from "./TopHeader";
import Avatar from "./Avatar";
import SearchBar from "./SearchBar";

function Notification() {
    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 border-x border-rule-light dark:border-rule-dim">
                <TopHeader />
                <article tabIndex={0} className="flex py-2 px-5 bg-card-light dark:bg-card-dim border-b border-inherit dark:border-inherit">
                    <FontAwesomeIcon icon={faBell} size="xl" className="text-primary pe-2" />
                    <div className="flex flex-col items-start">
                        <div className="pb-2">
                            <Avatar />
                        </div>
                        <p>New post notifications for
                            <a href="#" className=""> Account Name</a>
                            <span className="text-ink-gray dark:text-ink-slate"> . 1h</span>
                        </p>
                    </div>
                </article>
            </div>
            <SearchBar />
        </>
    );
}

export default Notification;