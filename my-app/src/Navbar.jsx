import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faMagnifyingGlass } from '@fortawesome/free-solid-svg-icons';
import { faHouse, faCompass, faBell, faCommentDots, faUser } from "@fortawesome/free-regular-svg-icons";

function Navbar() {
  const menuItems = [
    { name: "Home", icon: faHouse },
    { name: "Explore", icon: faMagnifyingGlass },
    { name: "Notification", icon: faBell },
    { name: "Chat", icon: faCommentDots },
    { name: "Profile", icon: faUser }
  ];

  const liStyle = "px-3 xl:px-4 py-3 xl:pr-8 rounded-full hover:bg-slate-200 dark:hover:bg-slate-900 transition-colors cursor-pointer";

  return (
    <nav className="xl:ml-16 w-fit xl:w-1/4">
      <ul>
        {/* <li>logo</li> */}
        {menuItems.map((item, index) => (
          <div key={index} className="flex items-center">
            <li className={liStyle}>
              <FontAwesomeIcon icon={ item.icon } size="xl" className="xl:mr-3 dark:text-white"/>
              <span className="hidden xl:inline-block">{item.name}</span>
            </li>
          </div>
        ))}
        {/* <li><button>Post</button></li> */}
      </ul>
    </nav>
  );
} 

export default Navbar;
