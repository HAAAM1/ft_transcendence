import Avatar from "./Avatar";
import { Link } from 'react-router-dom';

function ChatItem() {
    return (
        <li>
            <Link to={"/chat/conversation/1"} className="flex px-2 m-2 overflow-hidden pill rounded-xl">
                <Avatar size={48} />
                <div className="w-full ms-4 min-w-0">
                    <div className="flex justify-between">
                        <span className="truncate max-w-9/10 font-bold">Name</span>
                        <span className="text-ink-gray dark:text-ink-slate">now</span>
                    </div>
                    <span className="text-ink-gray dark:text-ink-slate truncate max-w-9/10">sender: last message</span>
                </div>
            </Link>
        </li>
    );
}

export default ChatItem;