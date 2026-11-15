import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faMagnifyingGlass } from '@fortawesome/free-solid-svg-icons';
import { faHouse, faBell, faComment, faUser, faPenToSquare } from "@fortawesome/free-regular-svg-icons";
import defaultProfile from '../assets/default_profile.png'
import { Link } from 'react-router-dom';
import Logo from './Logo';
import { useLocation } from 'react-router-dom';


function SideNavbar() {
	const { pathname } = useLocation();
	const isChat = pathname === "/chat";

	const menuItems = [
		{ name: "Home", icon: faHouse, path: "/" },
		{ name: "Explore", icon: faMagnifyingGlass, path: "/explore" },
		{ name: "Notifications", icon: faBell, path: "/notifications" },
		{ name: "Chat", icon: faComment, path: "/chat" },
		{ name: "Profile", icon: faUser, path: "/profile" }
	];

	const Style = "flex p-3 rounded-full hover:bg-slate-200 focus:bg-slate-200 dark:hover:bg-slate-800 dark:focus:bg-slate-800 transition-colors";

	return (
		<div className="sticky top-0 self-start min-h-screen hidden sm:flex">
			<nav className={`px-2 flex flex-col justify-between w-20 ${!isChat? "xl:w-65" : ""} transition-[width]`}>
				<div className="flex flex-col items-center w-full">
					<div className={`p-3 mb-3 ${!isChat ? "xl:self-start" : ""}`}>
						<Logo />
					</div>
					<ul className={`${!isChat ? "xl:w-full" : ""}`}>
						{menuItems.map((item, index) => (
							<li title={item.name} key={index} className="mb-3">
								<Link className={Style} to={item.path} >
									<FontAwesomeIcon icon={item.icon} size="xl" className={`${!isChat ? "xl:me-3" : ""}`} />
									<span className={`hidden ${!isChat ? "xl:inline" : ""} `}>{item.name}</span>
								</Link>
							</li>
						))}
					</ul>
					<button className={`hidden ${!isChat ? "xl:block" : ""} mt-3 btn w-full py-3`}>Tweet</button>
					<button title="Post" className={`fab ${!isChat ? "xl:hidden" : ""}`}>
						<FontAwesomeIcon icon={faPenToSquare} size="xl" className="text-ink-white" />
					</button>
				</div>
				<button className={`${Style} justify-center items-center my-2 cursor-pointer`}>
					<img src={defaultProfile} className={`size-10 rounded-full ${!isChat ? "xl:me-3" : ""} `} alt="default profile image" />
					<div className={`hidden text-start ${!isChat ? "xl:block" : ""} w-full overflow-hidden `}>
						<p className="font-bold truncate">Name</p>
						<p className="text-ink-gray dark:text-ink-slate truncate"><bdi>@username</bdi></p>
					</div>
				</button>
			</nav>
		</div>
	);
}

export default SideNavbar;
