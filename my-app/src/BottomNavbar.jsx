import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faMagnifyingGlass } from '@fortawesome/free-solid-svg-icons';
import { faHouse, faBell, faComment, faPenToSquare } from "@fortawesome/free-regular-svg-icons";
import defaultProfile from '../assets/default_profile.png'
import { Link } from 'react-router-dom';
import { useLocation } from 'react-router-dom';
import { HiOutlineSearch } from "react-icons/hi";


function BottomNavbar({ onOpenPopup }) {
	const menuItems = [
		{ icon: faHouse, path: "/" },
		{ icon: faMagnifyingGlass, path: "/explore" },
		{ icon: faBell, path: "/notifications" },
		{ icon: faComment, path: "/chat" },
		{ icon: defaultProfile, path: "/profile" }
	];
	const { pathname } = useLocation();
	const style = pathname.startsWith("/chat/conversation/") ? "hidden" : "";

	return (
		<nav className={`fixed bottom-0 w-full bg-light-bg dark:bg-dark-bg border-t border-rule-light dark:border-rule-dim ${style} sm:hidden`}>
			<ul className="flex justify-around items-center">
				{menuItems.map((item, index) => (
					<li key={index}>
						<Link className="block w-full p-3 pill" to={item.path}>
							{item.icon === defaultProfile ?
								<img src={defaultProfile} className=" w-8 rounded-full" alt="profile image" />
								:
								item.path === "/explore" ?
									<HiOutlineSearch size={30} />
									:
									<FontAwesomeIcon icon={item.icon} size="xl" />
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