import { FontAwesomeIcon } from '@fortawesome/react-fontawesome'
import { faHouse, faBell, faComment, faUser, faPenToSquare } from "@fortawesome/free-regular-svg-icons";
import defaultProfile from '../assets/default_profile.png'
import { Link } from 'react-router-dom';
import Logo from './Logo';
import { useLocation } from 'react-router-dom';
import { HiOutlineSearch } from "react-icons/hi";
import { LuUsers } from "react-icons/lu";


function SideNavbar({ openPopUp }) {
	const { pathname } = useLocation();
	const isChat = pathname.startsWith("/chat");
	const menuItems = [
		{ name: "Home", icon: faHouse, path: "/" },
		{ name: "Explore", icon: HiOutlineSearch, path: "/explore" },
		{ name: "Notifications", icon: faBell, path: "/notifications" },
		{ name: "Friends", icon: LuUsers, path: "/friends" },
		{ name: "Chat", icon: faComment, path: "/chat" },
		{ name: "Profile", icon: faUser, path: "/profile" }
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
										{item.name === "Explore" ?
											<HiOutlineSearch size={30} className={`${!isChat ? "xl:me-3" : ""}`} />
											:
											item.name === "Friends" ?
												<LuUsers size={30} className={`${!isChat ? "xl:me-3" : ""}`} />
												:
												<FontAwesomeIcon icon={item.icon} size="xl" className={`${!isChat ? "xl:me-3" : ""}`} />
										}
										<span className={`hidden overflow-hidden whitespace-nowrap ${!isChat ? "xl:inline" : ""} `}>{item.name}</span>
									</Link>
								</li>
							))}
						</ul>
						<button onClick={openPopUp} className={`hidden ${!isChat ? "xl:block" : ""} mt-3 btn w-full overflow-hidden whitespace-nowrap`}>
							<FontAwesomeIcon icon={faPenToSquare} size="lg" className="text-ink-white me-1" />
							<span>Create post</span>
						</button>
						<button onClick={openPopUp} title="Post" className={`fab ${!isChat ? "xl:hidden" : ""}`}>
							<FontAwesomeIcon icon={faPenToSquare} size="xl" className="text-ink-white" />
						</button>
					</div>
					<button className="flex p-3 py-2 pill justify-center items-center my-2 cursor-pointer">
						<img src={defaultProfile} className={`size-10 rounded-full ${!isChat ? "xl:me-3" : ""}`} alt="default profile image" />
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
