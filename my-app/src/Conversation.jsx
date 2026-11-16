import ChatHeader from "./ChatHeader";
import Message from "./Message";
import MessageInput from "./MessageInput";

function Conversation() {
    return (
        <>
            <ChatHeader />
            <div className="p-4 flex flex-col">
                {/* <Message />
                <Message />
                <Message />
                <Message />
                <Message />
                <Message /> */}
            </div>
            <MessageInput />
        </>
    );
}

export default Conversation;