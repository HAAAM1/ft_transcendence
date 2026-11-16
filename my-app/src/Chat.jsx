import Post from "./Post";
import TopHeader from "./TopHeader";
import ChatHeader from "./ChatHeader";
import ChatSideBar from "./ChatSideBar";
import MessageInput from "./MessageInput";

function Chat() {
    return (
        <div className="flex h-screen">
            <div tabIndex={0} className="overflow-y-auto w-md border-x border-rule-light dark:border-rule-dim">
                <TopHeader />
                <ChatSideBar />
            </div>
            <div className="w-2xl overflow-y-auto">
                <ChatHeader />
                <Post />
                <Post />
                <MessageInput />
            </div>
        </div>
    );
}

export default Chat;