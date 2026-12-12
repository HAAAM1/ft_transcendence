import ChatItem from "./ChatItem";
import { useTranslation } from "react-i18next";
import SearchBar from "../../../components/ui/SearchBar";

function ChatSideBar() {
    const { t } = useTranslation("chat")
    return (
        <section tabIndex={0} className="overflow-y-auto h-full border-x lg:border-e-0 border-rule-light dark:border-rule-dim w-full sm:w-150 max-w-full 2md:w-sm xl:w-100">
            <header className="sticky top-0 bg-light-bg dark:bg-dark-bg p-4 pb-1 border-b border-inherit z-10">
                <h2 className="h2 mb-5">{t("title")}</h2>
                <SearchBar />
            </header>
            <ul className="p-2">
                {Array.from({ length: 15 }, (_, index) => (
                    <ChatItem key={index} />
                ))}
            </ul>
        </section>
    );
}

export default ChatSideBar;