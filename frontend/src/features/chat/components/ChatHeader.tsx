import Avatar from "../../../components/ui/Avatar";
import BackButton from "../../../components/ui/BackButton";
import { useTranslation } from "react-i18next";
import { DotsThreeIcon as DotsThree } from "@phosphor-icons/react";


function ChatHeader() {
    const {t} = useTranslation("chat_header")
    return (
        <header className="sticky top-0 p-3 border-b border-rule-light dark:border-rule-dim bg-light-bg dark:bg-dark-bg">
            <div className="flex items-center">
                <div className="flex items-center 2md:hidden">
                    <BackButton />
                </div>
                <div tabIndex={0} className="flex items-center min-w-0 gap-3 flex-1 ms-11 2md:ms-0">
                    <Avatar />
                    <div className="flex flex-col min-w-0">
                        <p className="h5 truncate">Name</p>
                        <span className="text-xs font-bold mt-0.5 truncate text-ink-gray dark:text-ink-slate">{t("online")}</span>
                    </div>
                </div>
                <button aria-label="More options" className="pill p-2">
                    <DotsThree size={20} weight="bold" />
                </button>
            </div>
        </header>
    );
}

export default ChatHeader;
