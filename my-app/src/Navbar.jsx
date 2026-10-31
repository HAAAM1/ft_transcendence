import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faMagnifyingGlass } from '@fortawesome/free-solid-svg-icons';
import { faHouse, faBell, faCommentDots, faUser } from "@fortawesome/free-regular-svg-icons";
import siteLogo from '../assets/logo.png'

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
		<header className="flex justify-end  xl:w-1/5">
			<nav className="fixed bottom-0 left-0 w-full px-2 bg-white dark:bg-black \
							sm:flex sm:flex-col sm:items-center sm:top-0 sm:w-20 xl:left-auto xl:w-65 xl:items-start">
				<div className="p-3 hidden sm:inline-block">
					<a href="#">
						<img src={siteLogo} alt="twitter" className="w-10 h-10" />
					</a>
				</div>
				<ul className="flex justify-around xl:w-full sm:flex-col">
					{menuItems.map((item, index) => (
						<li key={index} className="flex items-center sm:w-full">
							<a className={liStyle} href='#'>
								<FontAwesomeIcon icon={item.icon} size="xl" className=" dark:text-white xl:mr-3" />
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
