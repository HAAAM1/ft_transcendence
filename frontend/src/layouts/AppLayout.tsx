import LegalLinks from "../components/layout/LegalLinks";
import BottomNavbar from "../components/layout/BottomNavbar"
import SideNavbar from "../components/layout/SideNavbar"
import { useLoaderData, useLocation, useNavigate, useOutletContext, useRevalidator } from 'react-router';
import CreatePost from "../features/posts/components/CreatePost";
import { useState, useEffect, Dispatch, SetStateAction } from 'react';
import MobileSideBar from "../components/layout/MobileSideBar";
import SearchBar from "../components/ui/SearchBar";
import OnlineFriends from "../features/friends/components/OnlineFriends";
import useMediaQuery from "../hooks/useMediaQuery";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { Outlet, matchPath, useNavigation, replace, type ClientLoaderFunctionArgs } from "react-router";
import { useChatUnreadCounts, useUnreadCount } from "../hooks/notifications";
import { client } from "../client/client.gen";
import { accountKeys, commentKeys, postKeys } from "../hooks/keys";
import { AccountsService, type MessageRead } from "../client";
import { appendMessageToCache, removeMessageFromCache } from "../hooks/messages";
import { queryClient } from "../queryClient";

export function shouldRevalidate() {
    return true;
}

export async function clientLoader({ request }: ClientLoaderFunctionArgs) {

    const { response, data } = await AccountsService.readCurrentAccount({
        credentials: "include",
        throwOnError: false
    });

    if (response?.status === 401) {
        queryClient.clear();
        throw replace(new URL(request.url).pathname === "/" ? "/signup" : "/login");
    }
    if (!response?.ok || !data) {
        throw new Error("Could not verify your session.");
    }

    queryClient.setQueryData(["user"], data);
    const url = new URL(request.url);
    if (matchPath("/profile", url.pathname)) {
        throw replace(`/profile/${data.id}`);
    }
    return data.id;
}

type LayoutContext = {
  onOpenSideBar: Dispatch<SetStateAction<boolean>>;
  onlineById: Record<number, boolean | null>;
};

export function useLayoutContext() {
  return useOutletContext<LayoutContext>();
}

export default function AppLayout() {
    const accountId = useLoaderData<number>();
    const { data: unread = 0 } = useUnreadCount(accountId);
    const { data: unreadChats = [] } = useChatUnreadCounts();
    const unreadMessages = unreadChats.reduce((total, chat) => total + chat.unread_count, 0);
    const navigation = useNavigation();
    const navigate = useNavigate();
    const { pathname, search, hash, state } = useLocation();
    const isLargeScreen = useMediaQuery("(min-width: 61rem)");
    const loadingProfile = navigation.state === "loading"
        && navigation.location.pathname !== pathname
        && matchPath("/profile/:id?", navigation.location.pathname);
    const isOpen = state?.popupOpen === true;
    const [isSidebarOpen, setIsSidebarOpen] = useState(false);
    const [onlineById, setOnlineById] = useState<Record<number, boolean | null>>({});
    const style = pathname.startsWith("/chat/conversation/") ? "" : "pb-14 sm:pb-0";

    useEffect(() => {
        const events = new EventSource(`${client.getConfig().baseUrl}/events`, { withCredentials: true });
        let hasOpenedOnce = false;

        events.onopen = () => {
            setOnlineById({});
            if (hasOpenedOnce) {
                refreshMessages();
            }
            hasOpenedOnce = true;
        };
        events.addEventListener("presence", event => {
            const changes = JSON.parse(event.data);
            setOnlineById(previous => ({ ...previous, ...changes }));
        });
        events.onerror = () => setOnlineById({});

        function refreshFriends() {
            queryClient.invalidateQueries({ queryKey: ["notifications", accountId] });
            queryClient.invalidateQueries({ queryKey: ["searchFriendRequests", accountId] });
            queryClient.invalidateQueries({ queryKey: ["friends", accountId] });
            queryClient.invalidateQueries({ queryKey: postKeys.friends });
            queryClient.invalidateQueries({ queryKey: ["profile"] });
        }

        function refreshMessages(conversationId?: number) {
            if (conversationId != null) {
                queryClient.invalidateQueries({ queryKey: ["messages", accountId, conversationId] });
            } else {
                queryClient.invalidateQueries({ queryKey: ["messages", accountId] });
            }
            queryClient.invalidateQueries({ queryKey: ["conversations", accountId] });
            queryClient.invalidateQueries({ queryKey: ["chat-unread", accountId] });
            queryClient.invalidateQueries({ queryKey: ["profile"] });
        }

        events.addEventListener("notification", () => {
            queryClient.invalidateQueries({ queryKey: ["notifications", accountId] });
        });
        events.addEventListener("data_changed", event => {
            const { scope } = JSON.parse(event.data) as { scope?: string };
            switch (scope) {
                case "posts":
                case "comments":
                    queryClient.invalidateQueries({ queryKey: postKeys.all });
                    queryClient.invalidateQueries({ queryKey: commentKeys.all });
                    break;
                case "bookmarks":
                    queryClient.invalidateQueries({ queryKey: postKeys.bookmarks(accountId) });
                    queryClient.invalidateQueries({ queryKey: postKeys.all });
                    break;
                case "profile":
                    queryClient.invalidateQueries({ queryKey: ["profile"] });
                    queryClient.invalidateQueries({ queryKey: accountKeys.current });
                    queryClient.invalidateQueries({ queryKey: postKeys.all });
                    queryClient.invalidateQueries({ queryKey: commentKeys.all });
                    queryClient.invalidateQueries({ queryKey: ["friends", accountId] });
                    queryClient.invalidateQueries({ queryKey: ["conversations", accountId] });
                    break;
                case "friends":
                    refreshFriends();
                    break;
                case "account":
                    queryClient.invalidateQueries({ queryKey: accountKeys.current });
                    break;
                case "sessions":
                    queryClient.invalidateQueries({ queryKey: ["sessions"] });
                    queryClient.invalidateQueries({ queryKey: ["current-session"] });
                    break;
                case "api_keys":
                    queryClient.invalidateQueries({ queryKey: ["api-keys"] });
                    break;
            }
        });
        events.addEventListener("friendship_changed", refreshFriends);
        events.addEventListener("new_message", event => {
            const { conversation_id, message } = JSON.parse(event.data) as {
                conversation_id?: number;
                message?: MessageRead;
            };
            if (message) {
                appendMessageToCache(queryClient, accountId, message);
            }
            refreshMessages(conversation_id);
        });
        events.addEventListener("message_deleted", event => {
            const { conversation_id, message_id } = JSON.parse(event.data) as {
                conversation_id?: number;
                message_id?: number;
            };
            if (conversation_id != null && message_id != null) {
                removeMessageFromCache(queryClient, accountId, conversation_id, message_id);
            }
            refreshMessages(conversation_id);
        });
        return () => events.close();
    }, [accountId]);

    const handleOpenPopUp = () => {
        navigate({ pathname, search, hash }, {
            state: { ...state, popupOpen: true },
            preventScrollReset: true,
        });
    };

    const handlePostCreated = (postId: number) => {
        navigate(`/post/${postId}`, { replace: true });
    };

    useEffect(() => {
        if (!isOpen) return;

        const handleEscapeKey = (event: KeyboardEvent) => {
            if (event.key === "Escape" && !event.repeat) {
                navigate(-1);
            }
        };

        const overflow = document.body.style.overflow;
        document.body.style.overflow = "hidden";
        window.addEventListener("keydown", handleEscapeKey);

        return () => {
            document.body.style.overflow = overflow;
            window.removeEventListener("keydown", handleEscapeKey);
        };
    }, [isOpen, navigate]);

    return (
        <div className={`flex justify-center min-h-screen bg-light-bg text-ink-black dark:bg-dark-bg dark:text-ink-white break-all font-sans`} >
            <SideNavbar unread={unread} unreadMessages={unreadMessages} onOpenPopup={handleOpenPopUp} />
            <main className={`flex w-full min-w-0 sm:w-fit ${style}`}>
                {loadingProfile ? (
                    <div className="w-full sm:w-150 max-w-full">
                        <LoadingSpinner />
                    </div>
                ) : (
                    <Outlet context={{ onOpenSideBar: setIsSidebarOpen, onlineById } satisfies LayoutContext} />
                )}
                {isLargeScreen && !pathname.startsWith("/chat") && (
                    <aside className="sticky top-0 self-start flex flex-col gap-2 w-70 mx-3 max-h-dvh pb-3">
                        {!matchPath("/explore", pathname) && <SearchBar key={pathname} />}
                        <OnlineFriends accountId={accountId} onlineById={onlineById} />
                    </aside>
                )}
            </main>
            <BottomNavbar unread={unread} unreadMessages={unreadMessages} onOpenPopup={handleOpenPopUp} />
            <MobileSideBar onCloseSideBar={setIsSidebarOpen} isSidebarOpen={isSidebarOpen} />
            {isOpen && <CreatePost onClosePopUp={() => navigate(-1)} onCreated={handlePostCreated} />}
            {isSidebarOpen && <div className="fixed top-0 w-full h-full z-12 bg-overlay"></div>}
        </div>
    )
}

export function ErrorBoundary({error}) {
    const { revalidate, state } = useRevalidator();
    return (
        <>
            <section className="w-full">
                {state === "loading" ? (
                    <LoadingSpinner />
                ) : (
                    <div className="p-6 text-center">
                        <p role="alert">{error.message}</p>
                        <button className="btn mt-3" disabled={state !== "idle"} onClick={() => revalidate()}>
                            Try again
                        </button>
                        <LegalLinks />
                    </div>
                )}
            </section>
        </>
    );
}
