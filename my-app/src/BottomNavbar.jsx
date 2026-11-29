import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faPenToSquare } from "@fortawesome/free-regular-svg-icons";
import defaultProfile from '../assets/default_profile.png'
import { Link } from 'react-router-dom';
import { useLocation } from 'react-router-dom';
import { Home, Search, Bell, Users, MessageCircle, Settings } from "lucide-react";


function BottomNavbar({ onOpenPopup }) {
	const menuItems = [
		{ icon: Home, path: "/" },
		{ icon: Search, path: "/explore" },
		// { icon: Bell, path: "/notifications" },
		{ icon: Users, path: "/friends" },
		{ icon: MessageCircle, path: "/chat" },
		{ icon: defaultProfile, path: "/profile" },
		// { icon: Settings, path: "/settings" }
	];
	const { pathname } = useLocation();
	const style = pathname.startsWith("/chat/conversation/") ? "hidden" : "";

	return (
		<nav className={`fixed bottom-0 w-full bg-light-bg dark:bg-dark-bg border-t border-rule-light dark:border-rule-dim ${style} sm:hidden`}>
			<ul className="flex justify-around items-center">
				{menuItems.map((item, index) => (
					<li key={index}>
						<Link className="block w-full p-3 pill" to={item.path}>
							{item.path === "/profile" ?
								<img src={defaultProfile} className=" w-8 rounded-full" alt="profile image" />
								:
								<item.icon size={25} />
							}
						</Link>
					</li>
				))}
			</ul>
			<button onClick={onOpenPopup} className={`fixed bottom-18 right-5 fab ${pathname.startsWith("/chat") ? "hidden" : ""}`}>
				<FontAwesomeIcon icon={faPenToSquare} size="xl" className="text-ink-white" />
			</button>
		</nav>
	);
}

export default BottomNavbar;