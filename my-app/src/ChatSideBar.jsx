import ChatItem from "./ChatItem";
import TopHeader from "./TopHeader";

function ChatSideBar() {
    return (
        <section tabIndex={0} className="overflow-y-auto h-full border-x lg:border-e-0 border-rule-light dark:border-rule-dim w-full sm:w-150 max-w-full 2md:w-sm xl:w-100">
            <TopHeader />
            <ul className="p-2">
                {Array.from({ length: 15 }, (_, index) => (
                    <ChatItem key={index} />
                ))}
            </ul>
        </section>
    );
}

export default ChatSideBar;