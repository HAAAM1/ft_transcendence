import { NavLink } from 'react-router';
import { useLocation } from 'react-router';
import { HouseIcon as House, MagnifyingGlassIcon as MagnifyingGlass, BellIcon as Bell, UsersIcon as Users, ChatCircleIcon as ChatCircle, UserIcon as User, NotePencilIcon as NotePencil } from "@phosphor-icons/react";
import type { IconWeight } from "@phosphor-icons/react";

interface BottomNavbarProps {
	unread: number;
	onOpenPopup: () => void;
}

function BottomNavbar({ onOpenPopup, unread }: BottomNavbarProps) {
	const menuItems: { icon: typeof House; path: string; activeWeight?: IconWeight }[] = [
		{ icon: House, path: "/" },
		{ icon: MagnifyingGlass, path: "/explore", activeWeight: "bold" },
		{ icon: Bell, path: "/notifications" },
		{ icon: Users, path: "/friends" },
		{ icon: ChatCircle, path: "/chat" },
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
									<span className="relative block">
										<item.icon size={30} weight={isActive ? (item.activeWeight ?? "fill") : "regular"} />
										{item.path === "/notifications" && unread > 0 && (
											<span className="absolute -top-1 -end-1 rounded-full bg-primary px-1 text-xs font-bold text-white">
												{unread > 99 ? "99+" : unread}
											</span>
										)}
									</span>
								</div>
							)}
						</NavLink>
					</li>
				))}
			</ul>
			<button onClick={onOpenPopup} className={`fixed bottom-18 inset-e-5 fab p-3 ${pathname.startsWith("/chat") ? "hidden" : ""}`}>
				<NotePencil size={30} />
			</button>
		</nav>
	);
}

export default BottomNavbar;
