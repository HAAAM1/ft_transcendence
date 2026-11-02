import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faMagnifyingGlass } from '@fortawesome/free-solid-svg-icons';
import { faHouse, faBell, faCommentDots, faUser, faPenToSquare } from "@fortawesome/free-regular-svg-icons";

function BottomNavbar() {
	const menuItems = [faHouse, faMagnifyingGlass, faBell, faCommentDots, faUser];
	const liStyle = "block w-full p-3 rounded-full hover:bg-slate-200 dark:hover:bg-slate-800 transition-colors cursor-pointer";

	return (
		<nav className="fixed bottom-0 w-full bg-white dark:bg-dark-bg border-t border-rule-light dark:border-rule-dim sm:hidden">
			<ul className="flex justify-around">
				{menuItems.map((item, index) => (
					<li title={item.name} key={index}>
						<a className={liStyle} href='#'>
							<FontAwesomeIcon icon={item} size="xl" className="dark:text-white" />
						</a>
					</li>
				))}
			</ul>
			<button title="Post" className="fixed bottom-18 right-5 fab">
				<FontAwesomeIcon icon={faPenToSquare} size="xl" className="text-white" />
			</button>
		</nav>
	);
}

export default BottomNavbar;