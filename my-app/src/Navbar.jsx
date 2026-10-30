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

  const liStyle = "px-3 xl:px-4 py-3 rounded-full hover:bg-slate-200 dark:hover:bg-slate-900 transition-colors cursor-pointer";

  return (
	<header className="flex xl:w-1/5 justify-end">
		<nav className="fixed left-0 w-fit xl:w-[260px]">
			<ul>
				{/* <li>logo</li> */}
				{menuItems.map((item, index) => (
				<div key={index} className=" flex items-center">
					<li className={liStyle}>
					<FontAwesomeIcon icon={ item.icon } size="xl" className="xl:mr-3 dark:text-white"/>
					<span className="hidden xl:inline-block">{item.name}</span>
					</li>
				</div>
				))}
				{/* <li><button>Post</button></li> */}
			</ul>
		</nav>
	</header>
  );
}

export default Navbar;
