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
                    <a href="#" className="inline-block truncate max-w-4/5">Name</a>
                    <FontAwesomeIcon icon={faEllipsis} className="text-ink-gray dark:text-ink-slate p-2 cursor-pointer" />
                </div>
            </div>
        </div>
    );
}

export default ChatHeader;