import TopHeader from "./TopHeader";
// TODO(migration): The unsuffixed Phosphor export is deprecated; the Icon export is equivalent.
import { BellIcon as Bell } from "@phosphor-icons/react";

import Avatar from "./Avatar";
import SearchBar from "./SearchBar";

function Notification() {
    return (
        <>
            <section tabIndex={0} className="w-full sm:w-150 max-w-full border-x border-rule-light dark:border-rule-dim">
                <TopHeader title={"Notification"}/>
                <ul className="border-inherit">
                    <li tabIndex={0} className="flex gap-2 card py-2 px-5 rounded-none border-b border-inherit dark:border-inherit">
                        <div className="self-center rounded-full p-2 -translate-y-[25%]">
                            <Bell aria-hidden="true" weight="fill" size={25} className="text-primary" />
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
