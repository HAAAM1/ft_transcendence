import Avatar from "./Avatar";
import BackButton from "./BackButton";
import { useTranslation } from "react-i18next";
// TODO(migration): The unsuffixed Phosphor export is deprecated; the Icon export is equivalent.
import { DotsThreeIcon as DotsThree } from "@phosphor-icons/react";


function ChatHeader() {
    const {t} = useTranslation("chat_header")
    return (
        <header className="sticky top-0 p-3 border-b border-rule-light dark:border-rule-dim bg-light-bg dark:bg-dark-bg">
            <div className="flex items-center">
                <div className="2md:hidden">
                    <BackButton />
                </div>
                <div tabIndex={0} className="flex items-center min-w-0 gap-3 flex-1">
                    <Avatar />
                    <div className="flex flex-col min-w-0">
                        <p className="h5 truncate">Name</p>
                        <span className="text-xs font-bold mt-0.5 truncate text-ink-gray dark:text-ink-slate">{t("online")}</span>
                    </div>
                </div>
                <button className="pill p-2">
                    <DotsThree size={20} weight="bold" />
                </button>
            </div>
        </header>
    );
}

export default ChatHeader;
