import TopHeader from "./TopHeader";
import ChatSideBar from "./ChatSideBar";
import Conversation from "./Conversation";


function Chat() {
    return (
        <div className="flex h-screen w-full">
            <div tabIndex={0} className="overflow-y-auto border-x border-rule-light dark:border-rule-dim w-full lg:w-sm xl:w-md">
                <TopHeader />
                <ChatSideBar />
            </div>
            <div className="lg:flex flex-col overflow-y-auto border-e border-rule-light dark:border-rule-dim hidden lg:w-xl xl:w-2xl">
                <Conversation />
            </div>
        </div>
    );
}

export default Chat;