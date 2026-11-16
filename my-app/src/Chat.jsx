import TopHeader from "./TopHeader";
import ChatSideBar from "./ChatSideBar";
import Conversation from "./Conversation";

function Chat() {
    return (
        <div className="flex h-screen">
            <div tabIndex={0} className="overflow-y-auto w-md border-x border-rule-light dark:border-rule-dim">
                <TopHeader />
                <ChatSideBar />
            </div>
            <div className="relative w-2xl overflow-y-auto border-e border-rule-light dark:border-rule-dim">
                <Conversation />
            </div>

        </div>
    );
}

export default Chat;