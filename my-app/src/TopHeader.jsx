import { useLocation } from 'react-router-dom';
import SearchBar from './SearchBar';
import Logo from './Logo';

function TopHeader() {
	const liStyle = "block py-4 hover:bg-slate-200 focus:bg-slate-200 dark:hover:bg-slate-800 dark:focus:bg-slate-800 transition-colors";
	const { pathname } = useLocation();
	const isExplore = pathname === "/explore";
	const divStyle = isExplore ? "" : "sm:hidden";

	return (
		<header className="bg-light-bg dark:bg-dark-bg sticky top-0 border-b border-rule-light dark:border-rule-dim">
			<nav>
				<div className={`flex justify-center p-3 ${divStyle}`}>
					{isExplore ?
						<SearchBar />
						:
						<Logo />
					}
				</div>
				<ul className="flex text-center">
					<li className="w-1/2"><a href="#" className={liStyle}>For you</a></li>
					<li className="w-1/2"><a href="#" className={liStyle}>Following</a></li>
				</ul>
			</nav>
		</header>
	);
}

export default TopHeader;