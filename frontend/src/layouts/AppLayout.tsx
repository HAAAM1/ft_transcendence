import BottomNavbar from "../components/layout/BottomNavbar"
import SideNavbar from "../components/layout/SideNavbar"
import { useLocation, useNavigate, useOutletContext, useRevalidator } from 'react-router';
import CreatePost from "../features/posts/components/CreatePost";
import { useState, useEffect, Dispatch, SetStateAction } from 'react';
import MobileSideBar from "../components/layout/MobileSideBar";
import SearchBar from "../components/ui/SearchBar";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { Outlet, matchPath, useNavigation, replace, type ClientLoaderFunctionArgs } from "react-router";
import { AccountsService } from "../client";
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
        throw replace("/login");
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
};

export function useLayoutContext() {
  return useOutletContext<LayoutContext>();
}

export default function AppLayout() {
    const navigation = useNavigation();
    const navigate = useNavigate();
    const loadingProfile = navigation.state === "loading"
        && matchPath("/profile/:id?", navigation.location.pathname);
    const { pathname } = useLocation();
    const [isOpen, setIsOpen] = useState(false);
    const [isSidebarOpen, setIsSidebarOpen] = useState(false);
    const style = pathname.startsWith("/chat/conversation/") ? "" : "pb-14 sm:pb-0";

    const handleOpenPopUp = () => {
        window.history.pushState({ popupOpen: true }, '');
        setIsOpen(true);
    };

    const handlePostCreated = (postId: number) => {
        setIsOpen(false);
        navigate(`/post/${postId}`, { replace: !!window.history.state?.popupOpen });
    };

    const handleClosePopup = () => {
        if (window.history.state?.popupOpen) {
            window.history.back();
        } else {
            setIsOpen(false);
        }
    };

    useEffect(() => {
        const handlePopState = () => {
            setIsOpen(false);
        };

        window.addEventListener('popstate', handlePopState);

        return () => window.removeEventListener('popstate', handlePopState);
    }, []);

    useEffect((() => {
        const handleEscapeKey = (event: KeyboardEvent) => {
            if (event.key === 'Escape' && isOpen) {
                if (window.history.state?.popupOpen) {
                    window.history.back();
                }
                setIsOpen(false);
            }
        }

        if (isOpen) {
            document.body.style.overflow = "hidden";
            document.addEventListener('keydown', handleEscapeKey);
        } else {
            document.body.style.overflow = "";
        }

        return () => {
            document.body.style.overflow = "";
            document.removeEventListener('keydown', handleEscapeKey);
        };
    }), [isOpen]);

    return (
        <div className={`flex justify-center min-h-screen bg-light-bg text-ink-black dark:bg-dark-bg dark:text-ink-white break-all font-sans`} >
            <SideNavbar onOpenPopup={handleOpenPopUp} />
            <main className={`flex w-full min-w-0 sm:w-fit ${style}`}>
                {loadingProfile ? (
                    <>
                        <div className="w-full sm:w-150 max-w-full">
                            <LoadingSpinner />
                        </div>
                        <SearchBar />
                    </>
                ) : (
                    <Outlet context={{ onOpenSideBar: setIsSidebarOpen } satisfies LayoutContext} />
                )}
            </main>
            <BottomNavbar onOpenPopup={handleOpenPopUp} />
            <MobileSideBar onCloseSideBar={setIsSidebarOpen} isSidebarOpen={isSidebarOpen} />
            {isOpen && <CreatePost onClosePopUp={handleClosePopup} onCreated={handlePostCreated} />}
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
                    </div>
                )}
            </section>
        </>
    );
}