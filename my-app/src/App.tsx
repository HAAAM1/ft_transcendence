import BottomNavbar from "./BottomNavbar"
import SideNavbar from "./SideNavbar"
import Home from "./Home"
import { Routes, Route } from 'react-router-dom';
import Explore from "./Explore";
import Notification from "./Notification";
import Profile from "./Profile";
import Chat from "./Chat";
import { useLocation } from 'react-router-dom';
import LogIn from "./LogIn";
import SignUp from "./Signup";
import Friends from "./Friends";
import CreatePost from "./CreatePost";
import { useState, useEffect, type EffectCallback } from 'react';
import Settings from "./Settings";
import './i18n'

function App() {
	const { pathname } = useLocation();
	const [isOpen, setIsOpen] = useState(false);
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

	// TODO(migration): Existing cleanup returns another cleanup function, so the
	// keydown listener is not removed by React. Preserved to avoid changing behavior.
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
			return () => document.removeEventListener('keydown', handleEscapeKey);
		};
	}) as unknown as EffectCallback, [isOpen]);

	return (
		<div className={`flex justify-center min-h-screen bg-light-bg text-ink-black dark:bg-dark-bg dark:text-ink-white break-all`} >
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
							<Route path="/" element={<Home />} />
							<Route path="/explore" element={<Explore />} />
							<Route path="/notifications" element={<Notification />} />
							<Route path="/friends" element={<Friends />} />
							<Route path="/chat/*" element={<Chat />} />
							<Route path="/profile" element={<Profile />} />
							<Route path="/settings/*" element={<Settings />} />
						</Routes>
					</main>
					<BottomNavbar onOpenPopup={handleOpenPopUp} />
					{isOpen && <CreatePost onClosePopUp={handleClosePopup} />}
				</>
			}
		</div>
	)
}

export default App
