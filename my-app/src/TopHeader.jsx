import { useLocation } from 'react-router-dom';
import SearchBar from './SearchBar';
import Logo from './Logo';

function TopHeader() {
	const liStyle = "block py-4 hover:bg-slate-200 focus:bg-slate-200 dark:hover:bg-slate-800 dark:focus:bg-slate-800 transition-colors";
	const { pathname } = useLocation();
	const divStyle = pathname === "/" ? "sm:hidden" : "";

	return (
		<header className="bg-light-bg dark:bg-dark-bg sticky top-0 border-b border-rule-light dark:border-rule-dim">
			<nav>
				<div className={`flex justify-center p-3 ${divStyle}`}>
					{pathname === "/explore" ?
						<SearchBar />
						:
						pathname === "/" ?
							<Logo />
							:
							<span>{pathname[1].toUpperCase() + pathname.slice(2)}</span>
					}
				</div>
				<ul className={`flex text-center ${pathname === "/" ? "" : "hidden"}`}>
					<li className="w-1/2"><a href="#" className={liStyle}>For you</a></li>
					<li className="w-1/2"><a href="#" className={liStyle}>Following</a></li>
				</ul>
			</nav>
		</header>
	);
}

export default TopHeader;