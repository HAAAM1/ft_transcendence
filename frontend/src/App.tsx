import BottomNavbar from "./components/layout/BottomNavbar"
import SideNavbar from "./components/layout/SideNavbar"
import Home from "./pages/Home"
import { Routes, Route } from 'react-router-dom';
import Explore from "./pages/Explore";
import Notification from "./pages/Notification";
import Profile from "./pages/Profile";
import Chat from "./pages/Chat";
import { useLocation } from 'react-router-dom';
import LogIn from "./pages/LogIn";
import SignUp from "./pages/Signup";
import Friends from "./pages/Friends";
import CreatePost from "./features/posts/components/CreatePost";
import { useState, useEffect } from 'react';
import Settings from "./pages/Settings";
import MobileSideBar from "./components/layout/MobileSideBar";

function App() {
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
			{pathname === "/login" || pathname === "/signup" ?
				<main className="flex w-100 items-center">
					<Routes>
						<Route path="/login" element={<LogIn />} />
						<Route path="/signup" element={<SignUp />} />
					</Routes>
				</main>
				:
				<>
					<SideNavbar onOpenPopup={handleOpenPopUp} />
					<main className={`flex w-full min-w-0 sm:w-fit ${style}`}>
						<Routes>
							<Route path="/" element={<Home onOpenSideBar={setIsSidebarOpen} />} />
							<Route path="/explore" element={<Explore />} />
							<Route path="/notifications" element={<Notification />} />
							<Route path="/friends" element={<Friends />} />
							<Route path="/chat/*" element={<Chat />} />
							<Route path="/profile" element={<Profile />} />
							<Route path="/settings/*" element={<Settings />} />
						</Routes>
					</main>
					<BottomNavbar onOpenPopup={handleOpenPopUp} />
					<MobileSideBar onCloseSideBar={setIsSidebarOpen} isSidebarOpen={isSidebarOpen} />
					{isOpen && <CreatePost onClosePopUp={handleClosePopup} />}
					{isSidebarOpen && <div className="fixed top-0 w-full h-full z-12 bg-overlay"></div>}
				</>
			}
		</div>
	)
}

export default App
