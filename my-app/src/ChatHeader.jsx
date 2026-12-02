import Avatar from "./Avatar";
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faEllipsis } from '@fortawesome/free-solid-svg-icons';
import BackButton from "./BackButton";
import { useTranslation } from "react-i18next";


function ChatHeader() {
    const {t} = useTranslation("chat_header")
    return (
        <header className="sticky top-0 p-3 border-b border-rule-light dark:border-rule-dim bg-light-bg dark:bg-dark-bg">
            <div className="flex items-center">
                <div className="2md:hidden">
                    <BackButton />
                </div>
                <div tabIndex={0} className="flex items-center min-w-0 gap-3">
                    <Avatar />
                    <div className="flex flex-col min-w-0 flex-1">
                        <h5 className="h5 truncate">Name</h5>
                        <span className="text-xs mt-0.5 truncate text-ink-gray dark:text-ink-slate">{t("online")}</span>
                    </div>
                </div>
                <button className="p-2 py-1 text-ink-gray dark:text-ink-slate cursor-pointer">
                    <FontAwesomeIcon icon={faEllipsis} />
                </button>
            </div>
        </header>
    );
}

export default ChatHeader;