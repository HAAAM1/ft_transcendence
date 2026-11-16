import ChatHeader from "./ChatHeader";
import Message from "./Message";
import MessageInput from "./MessageInput";

function Conversation() {
    return (
        <>
            <ChatHeader />
            <div className="p-4 flex flex-col flex-1">
                {Array.from({ length: 3 }, (_, index) => (
                <Message key={index} />
            ))}
            </div>
            <MessageInput />
        </>
    );
}

export default Conversation;