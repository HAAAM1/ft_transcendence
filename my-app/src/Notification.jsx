import TopHeader from "./TopHeader";
import { Bell } from "lucide-react";
import Avatar from "./Avatar";
import SearchBar from "./SearchBar";

function Notification() {
    return (
        <>
            <section tabIndex={0} className="w-full sm:w-150 border-x border-rule-light dark:border-rule-dim overflow-hidden">
                <TopHeader />
                <ul className="border-inherit">
                    <li tabIndex={0} className="flex py-2 px-5 bg-card-light dark:bg-card-dim border-b border-inherit dark:border-inherit">
                        <div className="bg-primary self-center rounded-full p-2 -translate-y-1/4">
                            <Bell size={20} className="text-ink-white" />
                        </div>
                        <div className="flex flex-col overflow-hidden ms-5">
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
                    </li>
                </ul>
            </section>
            <SearchBar />
        </>
    );
}

export default Notification;