import Avatar from "./Avatar";

function ChatBanner() {
    return (
        <li className="flex px-2 py-2 m-2 overflow-hidden banner rounded-xl">
            <Avatar size={48} />
            <div className="w-full ms-4 min-w-0">
                <div className="flex justify-between">
                    <span className="truncate max-w-9/10">Name</span>
                    <span className="text-ink-gray dark:text-ink-slate">now</span>
                </div>
                <p className="text-ink-gray dark:text-ink-slate truncate max-w-9/10">sender: last message</p>
            </div>
        </li>
    );
}

export default ChatBanner;