import Avatar from "./Avatar";
import { Link } from 'react-router-dom';

function ChatItem() {
    return (
        <li>
            <Link to={"/chat/conversation/1"} className="block px-2 m-2 pill rounded-xl">
                <div className="flex w-full items-center gap-3">
                    <Avatar size={48} />
                    <div className="min-w-0 flex-1">
                        <h5 className="truncate h5">Name</h5>
                        <h6 className="h6 mt-1 font-semibold text-ink-gray dark:text-ink-slate truncate">Sender: last message</h6>
                    </div>
                    <span className="text-ink-gray dark:text-ink-slate self-start">now</span>
                </div>
            </Link>
        </li>
    );
}

export default ChatItem;