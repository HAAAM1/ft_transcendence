import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faMagnifyingGlass } from '@fortawesome/free-solid-svg-icons';
import { faHouse, faBell, faCommentDots, faPenToSquare } from "@fortawesome/free-regular-svg-icons";
import defaultProfile from '../assets/default_profile.png'
import { Link } from 'react-router-dom';


function BottomNavbar() {
	const menuItems = [
		{ icon: faHouse, path: "/" },
		{ icon: faMagnifyingGlass, path: "/explore" },
		{ icon: faBell, path: "/notification" },
		{ icon: faCommentDots, path: "/chat" },
		{ icon: defaultProfile, path: "/profile" }
	];

	const liStyle = "block w-full p-3 rounded-full hover:bg-slate-200 dark:hover:bg-slate-800 transition-colors cursor-pointer";

	return (
		<nav className="fixed bottom-0 w-full bg-white dark:bg-dark-bg border-t border-rule-light dark:border-rule-dim sm:hidden">
			<ul className="flex justify-around items-center">
				{menuItems.map((item, index) => (
					<li key={index}>
						<Link className={liStyle} to={item.path}>
							{item.icon !== defaultProfile ? <FontAwesomeIcon icon={item.icon} size="xl" className="dark:text-white" />
								: <img src={defaultProfile} className=" w-8 rounded-full" alt="default profile image" />}
						</Link>
					</li>
				))}
			</ul>
			<button className="fixed bottom-18 right-5 fab">
				<FontAwesomeIcon icon={faPenToSquare} size="xl" className="text-white" />
			</button>
		</nav>
	);
}

export default BottomNavbar;