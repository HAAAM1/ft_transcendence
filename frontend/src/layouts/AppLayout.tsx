import BottomNavbar from "../components/layout/BottomNavbar"
import SideNavbar from "../components/layout/SideNavbar"
import { useLocation, useOutletContext } from 'react-router';
import CreatePost from "../features/posts/components/CreatePost";
import { useState, useEffect, Dispatch, SetStateAction } from 'react';
import MobileSideBar from "../components/layout/MobileSideBar";
import { Outlet } from "react-router";

type LayoutContext = {
  onOpenSideBar: Dispatch<SetStateAction<boolean>>;
};

export function useLayoutContext() {
  return useOutletContext<LayoutContext>();
}

export default function AppLayout() {
    const { pathname } = useLocation();
    const [isOpen, setIsOpen] = useState(false);
    const [isSidebarOpen, setIsSidebarOpen] = useState(false);
    const style = pathname.startsWith("/chat/conversation/") ? "" : "pb-14 sm:pb-0";

    const handleOpenPopUp = () => {
        window.history.pushState({ popupOpen: true }, '');
        setIsOpen(true);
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
                <Outlet context={{ onOpenSideBar: setIsSidebarOpen } satisfies LayoutContext} />
            </main>
            <BottomNavbar onOpenPopup={handleOpenPopUp} />
            <MobileSideBar onCloseSideBar={setIsSidebarOpen} isSidebarOpen={isSidebarOpen} />
            {isOpen && <CreatePost onClosePopUp={handleClosePopup} />}
            {isSidebarOpen && <div className="fixed top-0 w-full h-full z-12 bg-overlay"></div>}
        </div>
    )
}