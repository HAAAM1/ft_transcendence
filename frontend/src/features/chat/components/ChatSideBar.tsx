import { useGetConversations } from "../../../hooks/conversations";
import ChatItem from "./ChatItem";
import { useTranslation } from "react-i18next";
import SearchBar from "../../../components/ui/SearchBar";
import MobileNavTrigger from "../../../components/layout/MobileNavTrigger";
import { useChatUnreadCounts } from "../../../hooks/notifications";

function ChatSideBar() {
    const { t } = useTranslation("chat");
    const chats = useGetConversations();
    const unreadCounts = useChatUnreadCounts();
    const unreadByConversation = new Map<number, number>(unreadCounts.data?.map(item => [item.conversation_id, item.unread_count] as const));
    return (
        <section tabIndex={0} className="overflow-y-auto h-full border-x lg:border-e-0 border-rule-light dark:border-rule-dim w-full sm:w-150 max-w-full 2md:w-sm xl:w-100">
            <header className="sticky top-0 bg-light-bg dark:bg-dark-bg p-4 pb-1 border-b border-inherit z-10">
                <div className="flex items-center mb-5 relative">
                    <div className="absolute sm:hidden">
                        <MobileNavTrigger />
                    </div>
                    <h2 className="h2 flex-1 text-center 2md:text-start">{t("title")}</h2>
                </div>
                <SearchBar />
            </header>
            <ul className="p-2">
                {chats.data?.map(chat => <ChatItem key={chat.id} chat={chat} unreadCount={unreadByConversation.get(chat.id) ?? 0} />)}
            </ul>
            {chats.isPending && <p role="status" className="text-center">{t("loading")}</p>}
            {chats.data?.length === 0 && <p className="text-center">{t("empty")}</p>}
            {chats.isError && <p role="alert" className="text-center">{t("error")}</p>}
            {(chats.hasNextPage || chats.isError) && (
                <button className="btn-outline mx-auto block my-3" disabled={chats.isFetching}
                    onClick={() => chats.isError && !chats.isFetchNextPageError ? chats.refetch() : chats.fetchNextPage()}>
                    {chats.isError ? t("retry") : t("more")}
                </button>
            )}
        </section>
    );
}

export default ChatSideBar;
