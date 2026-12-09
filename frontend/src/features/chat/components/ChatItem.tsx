import Avatar from "../../../components/ui/Avatar";
import { Link } from 'react-router-dom';

function ChatItem() {
    return (
        <li>
            <Link to={"/chat/conversation/1"} className="block px-2 m-2 pill rounded-xl">
                <div className="flex w-full items-center gap-3">
                    <Avatar size={48} />
                    <div className="min-w-0 flex-1">
                        <p className="truncate h5">Name</p>
                        <p className="h6 mt-1 text-ink-gray dark:text-ink-slate truncate">
                            <span>Sender:</span> last message
                        </p>
                    </div>
                    <span className="text-ink-gray dark:text-ink-slate self-start">now</span>
                </div>
            </Link>
        </li>
    );
}

export default ChatItem;