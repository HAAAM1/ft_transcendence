import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faMagnifyingGlass } from '@fortawesome/free-solid-svg-icons';
import { faHouse, faBell, faCommentDots, faUser, faPenToSquare } from "@fortawesome/free-regular-svg-icons";
import siteLogo from '../assets/logo.png'
import defaultProfile from '../assets/default_profile.png'
import { Link } from 'react-router-dom';

function SideNavbar() {
	const menuItems = [
		{ name: "Home", icon: faHouse, path: "/" },
		{ name: "Explore", icon: faMagnifyingGlass, path: "/explore" },
		{ name: "Notification", icon: faBell, path: "/notification" },
		{ name: "Chat", icon: faCommentDots, path: "/chat" },
		{ name: "Profile", icon: faUser, path: "/profile" }
	];

	const Style = "block p-3 rounded-full hover:bg-slate-200 focus:bg-slate-200 dark:hover:bg-slate-800 dark:focus:bg-slate-800 transition-colors";

	return (
		<div className="hidden sm:flex xl:justify-end xl:w-1/3">
			<nav className="fixed bottom-0 w-full px-2 \
							sm:flex sm:flex-col sm:justify-between sm:top-0 sm:w-20 xl:left-auto xl:w-65">
				<div className="flex flex-col items-center w-full">
					<div className="p-3 mb-3 xl:self-start">
						<a href="#">
							<img src={siteLogo} alt="twitter-logo" className="w-10" />
						</a>
					</div>
					<ul className="xl:w-full">
						{menuItems.map((item, index) => (
							<li title={item.name} key={index} className="mb-3">
								<Link className={Style} to={item.path} >
									<FontAwesomeIcon icon={item.icon} size="xl" className="dark:text-white xl:mr-3" />
									<span className="hidden xl:inline-block">{item.name}</span>
								</Link>
							</li>
						))}
					</ul>
					<button className="hidden xl:block mt-3 btn w-full py-3">Tweet</button>
					<button title="Post" className="fab xl:hidden">
						<FontAwesomeIcon icon={faPenToSquare} size="xl" className="text-white" />
					</button>
				</div>
				<button className={`${Style} flex items-center my-2 cursor-pointer`}>
					<img src={defaultProfile} className="size-10 rounded-full xl:mr-3" alt="default profile image" />
					<div className="hidden text-left xl:block w-full overflow-hidden">
						<p className="font-bold truncate">Name</p>
						<p className="text-ink-gray dark:text-ink-slate truncate">@username</p>
					</div>
				</button>
			</nav>
		</div>
	);
}

export default SideNavbar;
