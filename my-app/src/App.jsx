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


function App() {
	const { pathname } = useLocation();
	const style = pathname.startsWith("/chat") ? "lg:w-fit" : "sm:w-fit";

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
					<SideNavbar />
					<main className={`flex w-full min-w-0 ${style} ${pathname.startsWith("/chat/conversation/") ? "" : "pb-14 sm:pb-0"}`}>
						<Routes>
							<Route path="/" element={<Home />} />
							<Route path="/explore" element={<Explore />} />
							<Route path="/notifications" element={<Notification />} />
							<Route path="/friends" element={<Friends />} />
							<Route path="/chat/*" element={<Chat />} />
							<Route path="/profile" element={<Profile />} />
						</Routes>
					</main>
					<BottomNavbar />
					{/* <CreatePost /> */}
				</>
			}
		</div>
	)
}

export default App
