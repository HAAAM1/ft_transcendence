import BottomNavbar from "./BottomNavbar"
import SideNavbar from "./SideNavbar"
import Home from "./Home"
import { Routes, Route } from 'react-router-dom';
import Explore from "./Explore";
import Notification from "./Notification";
import Profile from "./Profile";
import Chat from "./Chat";
import SearchBar from "./SearchBar";
import { useLocation } from 'react-router-dom';


function App() {
	const { pathname } = useLocation();
	const style = pathname.startsWith("/chat") ? "lg:w-fit" : "sm:w-fit";

	return (
		<div className={`flex justify-center min-h-screen bg-light-bg text-ink-black dark:bg-dark-bg dark:text-ink-white
		${pathname.startsWith("/chat/conversation/") ? "" : "pb-14 sm:pb-0"}`} >
			<SideNavbar />
			<main className={`flex w-full min-w-0 ${style} break-all`}>
				<Routes>
					<Route path="/" element={<Home />} />
					<Route path="/explore" element={<Explore />} />
					<Route path="/notifications" element={<Notification />} />
					<Route path="/chat/*" element={<Chat />} />
					<Route path="/profile" element={<Profile />} />
				</Routes>
				{pathname !== "/explore" && !pathname.startsWith("/chat") && <SearchBar />}
			</main>
			<BottomNavbar />
		</div>
	)
}

export default App
