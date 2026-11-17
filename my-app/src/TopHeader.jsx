import { useLocation } from 'react-router-dom';
import SearchBar from './SearchBar';
import Logo from './Logo';

function TopHeader({ user }) {
	const liStyle = "block py-4 hover:bg-slate-200 focus:bg-slate-200 dark:hover:bg-slate-800 dark:focus:bg-slate-800 transition-colors";
	const { pathname } = useLocation();
	const isHome = pathname === "/";
	const divStyle = isHome ? "sm:hidden justify-center" : "";

	return (
		<header className="bg-light-bg dark:bg-dark-bg sticky top-0 border-b border-rule-light dark:border-rule-dim z-10">
			<nav>
				<div className={`flex px-4 py-2 ${divStyle}`}>
					{pathname === "/explore" ?
						<SearchBar />
						:
						isHome ?
							<Logo />
							:
							pathname === "/chat/" || pathname === "/chat" ?
								<div className="w-full">
									<span className="font-bold text-xl">{pathname[1].toUpperCase() + pathname.slice(2)}</span>
									<SearchBar />
								</div>
								:
								pathname === "/notifications" ?
									<span className="font-bold text-xl">{pathname[1].toUpperCase() + pathname.slice(2)}</span>
									:
									<div className="overflow-hidden">
										<p className="font-bold text-xl truncate">{user && user.name}</p>
										<p className="text-sm text-ink-gray dark:text-ink-slate">{user && user.posts} posts</p>
									</div>
					}
				</div>
				<ul className={`flex text-center ${isHome ? "" : "hidden"}`}>
					<li className="w-1/2"><a href="#" className={liStyle}>For you</a></li>
					<li className="w-1/2"><a href="#" className={liStyle}>Following</a></li>
				</ul>
			</nav>
		</header>
	);
}

export default TopHeader;