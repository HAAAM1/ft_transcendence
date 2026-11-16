import ChatItem from "./ChatItem";

function ChatSideBar() {
    return (
        <ul className="p-2">
            {Array.from({ length: 20 }, (_, index) => (
                <ChatItem key={index} />
            ))}
        </ul>
    );
}

export default ChatSideBar;