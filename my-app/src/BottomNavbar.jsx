import defaultProfile from '../assets/default_profile.png'
import { NavLink } from 'react-router-dom';
import { useLocation } from 'react-router-dom';
import { House, MagnifyingGlass, Bell, Users, ChatCircle, User, Gear, NotePencil } from "@phosphor-icons/react";


function BottomNavbar({ onOpenPopup }) {
	const menuItems = [
		{ icon: House, path: "/" },
		{ icon: MagnifyingGlass, path: "/explore", activeWeight: "bold" },
		// { icon: Bell, path: "/notifications" },
		{ icon: Users, path: "/friends" },
		{ icon: ChatCircle, path: "/chat" },
		{ icon: User, path: "/profile" },
		// { icon: Gear, path: "/settings" },
	];

	const { pathname } = useLocation();
	const style = pathname.startsWith("/chat/conversation/") ? "hidden" : "";

	return (
		<nav className={`fixed bottom-0 w-full bg-light-bg dark:bg-dark-bg border-t border-rule-light dark:border-rule-dim ${style} sm:hidden`}>
			<ul className="flex justify-around items-center">
				{menuItems.map((item, index) => (
					<li key={index}>
						<NavLink key={item.path} to={item.path} end={item.path === "/"}>
							{({ isActive }) => (
								<div className={`p-3 pill ${isActive ? "text-primary" : ""}`}>
									{item.path === "/profile" ?
										<img src={defaultProfile} className=" w-8 rounded-full" alt="profile image" />
										:
										<item.icon size={30} weight={isActive ? (item.activeWeight ?? "fill") : "regular"} />
									}
								</div>
							)}
						</NavLink>
					</li>
				))}
			</ul>
			<button onClick={onOpenPopup} className={`fixed bottom-18 right-5 fab p-3 ${pathname.startsWith("/chat") ? "hidden" : ""}`}>
				<NotePencil size={30} />
			</button>
		</nav>
	);
}

export default BottomNavbar;