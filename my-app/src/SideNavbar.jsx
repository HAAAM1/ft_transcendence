import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faMagnifyingGlass } from '@fortawesome/free-solid-svg-icons';
import { faHouse, faBell, faCommentDots, faUser, faPenToSquare } from "@fortawesome/free-regular-svg-icons";
import siteLogo from '../assets/logo.png'

function SideNavbar() {
	const menuItems = [
		{ name: "Home", icon: faHouse },
		{ name: "Explore", icon: faMagnifyingGlass },
		{ name: "Notification", icon: faBell },
		{ name: "Chat", icon: faCommentDots },
		{ name: "Profile", icon: faUser }
	];

	const liStyle = "block w-full p-3 rounded-full hover:bg-slate-200 dark:hover:bg-slate-800 transition-colors cursor-pointer";

	return (
		<div className="hidden sm:flex sm:justify-end xl:w-1/3">
			<nav className="fixed bottom-0 left-0 w-full px-2 bg-white dark:bg-dark-bg \
							sm:flex sm:flex-col sm:items-center sm:top-0 sm:w-20 \
							xl:left-auto xl:w-65 xl:items-start">
				<div className="p-3 mb-3 block">
					<a href="#">
						<img src={siteLogo} alt="twitter" className="w-10 h-10" />
					</a>
				</div>
				<ul className="xl:w-full">
					{menuItems.map((item, index) => (
						<li title={item.name} key={index} className="mb-3">
							<a className={liStyle} href='#'>
								<FontAwesomeIcon icon={item.icon} size="xl" className="dark:text-white xl:mr-3" />
								<span className="hidden xl:inline-block">{item.name}</span>
							</a>
						</li>
					))}
				</ul>
				<button className="hidden xl:block mt-3 btn w-full py-3">Tweet</button>
				<button title="Post" className="fab xl:hidden">
					<FontAwesomeIcon icon={faPenToSquare} size="xl" />
				</button>
			</nav>
		</div>
	);
}

export default SideNavbar;
