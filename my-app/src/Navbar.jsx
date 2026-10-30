import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faMagnifyingGlass } from '@fortawesome/free-solid-svg-icons';
import { faHouse, faBell, faCommentDots, faUser } from "@fortawesome/free-regular-svg-icons";

function Navbar() {
	const menuItems = [
		{ name: "Home", icon: faHouse },
		{ name: "Explore", icon: faMagnifyingGlass },
		{ name: "Notification", icon: faBell },
		{ name: "Chat", icon: faCommentDots },
		{ name: "Profile", icon: faUser }
	];

	const liStyle = "w-full px-3 py-3 rounded-full hover:bg-slate-200 dark:hover:bg-slate-900 transition-colors cursor-pointer xl:px-4";

	return (
		<header className="flex xl:w-1/5 justify-end">
			<nav className="fixed bottom-0 left-0 w-full sm:top-0 sm:w-fit xl:w-65">
				<ul className="flex sm:flex-col justify-around bg-white dark:bg-black">
					{/* <li>logo</li> */}
					{menuItems.map((item, index) => (
						<li key={index} className="flex items-center sm:w-full">
							<a className={liStyle} href='#'>
								<FontAwesomeIcon icon={item.icon} size="xl" className="xl:mr-3 dark:text-white" />
								<span className="hidden xl:inline-block">{item.name}</span>
							</a>
						</li>
					))}
					{/* <li><button>Post</button></li> */}
				</ul>
			</nav>
		</header>
	);
}

export default Navbar;
