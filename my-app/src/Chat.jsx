import Avatar from "./Avatar";
import TopHeader from "./TopHeader";
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faEllipsis } from '@fortawesome/free-solid-svg-icons';
import Post from "./Post";
import ChatBanner from "./ChatBanner";

function Chat() {
    return (
        <div className="flex h-screen">
            <div tabIndex={0} className="overflow-y-auto w-md border-x border-rule-light dark:border-rule-dim">
                <TopHeader />
                <ul className="p-2">
                    {Array.from({ length: 20 }, (_, index) => (
                        <ChatBanner key={index} />
                    ))}
                </ul>
            </div>
            <div className="w-2xl overflow-y-auto">
                <div className="sticky top-0 p-3 flex bg-light-bg dark:bg-dark-bg">
                    <div className="flex items-center min-w-0 w-full">
                        <Avatar />
                        <div className="ms-3 flex justify-between items-center w-full min-w-0">
                            <a href="#" className="inline-block truncate max-w-4/5">Name</a>
                            <FontAwesomeIcon icon={faEllipsis} className="text-ink-gray dark:text-ink-slate p-2 cursor-pointer" />
                        </div>
                    </div>
                </div>
                <Post />
                <Post />
            </div>
        </div>
    );
}

export default Chat;