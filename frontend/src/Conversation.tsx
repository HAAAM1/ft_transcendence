import ChatHeader from "./ChatHeader";
import Message from "./Message";
import MessageInput from "./MessageInput";

function Conversation() {
    return (
        <section className="flex flex-col overflow-y-auto h-full border-x border-rule-light dark:border-rule-dim max-w-full sm:w-150 2md:w-130 xl:w-200">
            <ChatHeader />
            <div className="p-4 flex flex-col flex-1">
                {Array.from({ length: 3 }, (_, index) => (
                    <Message key={index} />
                ))}
            </div>
            <MessageInput />
        </section>
    );
}

export default Conversation;