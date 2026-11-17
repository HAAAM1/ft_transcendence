import ChatItem from "./ChatItem";
import TopHeader from "./TopHeader";

function ChatSideBar() {
    return (
        <div tabIndex={0} className="overflow-y-auto h-full border-s border-rule-light dark:border-rule-dim w-full lg:w-sm xl:w-md">
            <TopHeader />
            <ul className="p-2">
                {Array.from({ length: 15 }, (_, index) => (
                    <ChatItem key={index} />
                ))}
            </ul>
        </div>
    );
}

export default ChatSideBar;