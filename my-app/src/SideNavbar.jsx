import { FontAwesomeIcon } from '@fortawesome/react-fontawesome'
import { faHouse, faBell, faComment, faUser, faPenToSquare } from "@fortawesome/free-regular-svg-icons";
import defaultProfile from '../assets/default_profile.png'
import { Link } from 'react-router-dom';
import Logo from './Logo';
import { useLocation } from 'react-router-dom';
import { Home, Search, Bell, Users, MessageCircle, User, Settings } from "lucide-react";
import { useTranslation } from 'react-i18next';

function SideNavbar({ onOpenPopup }) {
	const { pathname } = useLocation();
	const isChat = pathname.startsWith("/chat");
	const style = !isChat ? "xl:me-3" : "";
	const {t} = useTranslation("sidenavbar")
	const menuItems = [
		{ name: t("home"), icon: Home, path: "/" },
		{ name: t("explore"), icon: Search, path: "/explore" },
		{ name: t("notifications"), icon: Bell, path: "/notifications" },
		{ name: t("friends"), icon: Users, path: "/friends" },
		{ name: t("chat"), icon: MessageCircle, path: "/chat" },
		{ name: t("profile"), icon: User, path: "/profile" },
		{ name: t("settings"), icon: Settings, path: "/settings" }
	];

	return (
		<>
			<div className="sticky top-0 self-start min-h-screen hidden sm:flex">
				<nav className={`px-2 flex flex-col justify-between w-20 ${!isChat ? "xl:w-65" : ""} transition-[width] duration-250`}>
					<div className="flex flex-col items-center w-full">
						<div className={`p-3 mb-3 ${!isChat ? "xl:self-start" : ""}`}>
							<Logo />
						</div>
						<ul className={`${!isChat ? "xl:w-full" : ""}`}>
							{menuItems.map((item, index) => (
								<li title={item.name} key={index} className="mb-1">
									<Link className="flex items-center p-3 pill" to={item.path} >
										<item.icon size={30} className={style} />
										<span className={`hidden overflow-hidden whitespace-nowrap ${!isChat ? "xl:inline" : ""} `}>{item.name}</span>
									</Link>
								</li>
							))}
						</ul>
						<button onClick={onOpenPopup} title="Post" className={`fab ${!isChat ? "xl:w-full xl:py-3" : ""}  font-bold mt-3 xl:overflow-hidden xl:whitespace-nowrap`}>
							<FontAwesomeIcon icon={faPenToSquare} size="xl" className={`${!isChat ? "xl:me-1" : ""}`} />
							<span className={`hidden ${!isChat ? "xl:inline-block" : ""}`}>Post</span>
						</button>
					</div>
					<button className="flex p-3 py-2 pill justify-center items-center my-2 cursor-pointer">
						<img src={defaultProfile} className={`size-10 rounded-full ${style}`} alt="default profile image" />
						<div className={`hidden text-start ${!isChat ? "xl:block" : ""} w-full overflow-hidden`}>
							<span className="font-bold truncate">Name</span>
						</div>
					</button>
				</nav>
			</div>
		</>


	);
}

export default SideNavbar;
