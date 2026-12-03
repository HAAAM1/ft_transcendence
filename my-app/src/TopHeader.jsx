import { useLocation } from 'react-router-dom';
import SearchBar from './SearchBar';
import Logo from './Logo';
import NavMenu from './NavMenu';
import BackButton from './BackButton';

function TopHeader({ menuItems, onSetId, id, title }) {
	const location = useLocation();
	const { pathname } = location;
	const isHome = pathname === "/";
	const divStyle = isHome ? "sm:hidden justify-center" : "";

	return (
		<header className="flex bg-light-bg dark:bg-dark-bg sticky top-0 border-b border-rule-light dark:border-rule-dim z-10">
			<nav className="w-full">
				<div className="flex p-4">
					{title &&
						<div className="flex items-center">
							<BackButton />
							<h2 className="h2">{title}</h2>
						</div>
					}
				</div>
				{menuItems && <NavMenu items={menuItems} onSetId={onSetId} id={id} />}
			</nav>
		</header>
	);
}

export default TopHeader;