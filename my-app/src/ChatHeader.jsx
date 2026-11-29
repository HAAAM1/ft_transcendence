import Avatar from "./Avatar";
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faEllipsis } from '@fortawesome/free-solid-svg-icons';
import BackButton from "./BackButton";


function ChatHeader() {
    return (
        <div className="sticky top-0 p-3 border-b border-rule-light dark:border-rule-dim bg-light-bg dark:bg-dark-bg">
            <div className="flex items-center min-w-0 w-full">
                <div className="me-2 2md:hidden">
                    <BackButton path="/chat" />
                </div>
                <div tabIndex={0} className="flex items-center w-full min-w-0">
                    <Avatar />
                    <div className="flex max-w-4/5 flex-col min-w-0 ms-3">
                        <span className="truncate font-bold">Name</span>
                        <span className="text-xs truncate text-ink-gray dark:text-ink-slate">Online</span>
                    </div>
                </div>
                <button className="p-2 py-1 text-ink-gray dark:text-ink-slate cursor-pointer">
                    <FontAwesomeIcon icon={faEllipsis} />
                </button>
            </div>
        </div>
    );
}

export default ChatHeader;