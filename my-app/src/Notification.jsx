import TopHeader from "./TopHeader";
import { Bell } from "lucide-react";
import Avatar from "./Avatar";
import SearchBar from "./SearchBar";

function Notification() {
    return (
        <>
            <section tabIndex={0} className="w-full sm:w-150 max-w-full border-x border-rule-light dark:border-rule-dim">
                <TopHeader title={"Notification"}/>
                <ul className="border-inherit">
                    <li tabIndex={0} className="flex gap-5 card py-2 px-5 rounded-none border-b border-inherit dark:border-inherit">
                        <div className="bg-primary self-center rounded-full p-2 -translate-y-[25%]">
                            <Bell aria-hidden="true" size={20} className="text-ink-white" />
                        </div>
                        <div className="flex flex-col w-full min-w-0">
                            <div className="mb-2">
                                <Avatar />
                            </div>
                            <div className="flex">
                                <span className="shrink-0 whitespace-pre">New post notifications for </span>
                                <div className="flex min-w-0 flex-1">
                                    <a href="#" className="truncate">Account Name</a>
                                    <span className="text-ink-gray dark:text-ink-slate shrink-0"> . 1h</span>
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