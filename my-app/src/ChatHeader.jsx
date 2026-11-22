import Avatar from "./Avatar";
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faEllipsis } from '@fortawesome/free-solid-svg-icons';
import BackButton from "./BackButton";


function ChatHeader() {
    return (
        <div className="sticky top-0 p-3 border-b border-rule-light dark:border-rule-dim bg-light-bg dark:bg-dark-bg">
            <div className="flex items-center min-w-0 w-full">
                <div className="me-2 lg:hidden">
                    <BackButton path="/chat" />
                </div>
                <Avatar />
                <div className="ms-3 flex justify-between items-center w-full min-w-0">
                    <div className="flex w-full flex-col min-w-0">
                        <span className="truncate max-w-4/5 font-bold">Name</span>
                        <span className="text-xs truncate max-w-4/5 text-ink-gray dark:text-ink-slate">Online</span>
                    </div>
                    <FontAwesomeIcon icon={faEllipsis} className="text-ink-gray dark:text-ink-slate p-2 cursor-pointer" />
                </div>
            </div>
        </div>
    );
}

export default ChatHeader;