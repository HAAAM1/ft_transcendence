import { useLocation } from 'react-router-dom';
import SearchBar from './SearchBar';
import Logo from './Logo';
import NavMenu from './NavMenu';

function TopHeader({ user, menuItems }) {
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
							pathname.startsWith("/chat") ?
								<div className="w-full">
									<span className="font-bold text-xl">Chat</span>
									<SearchBar />
								</div>
								:
								pathname.startsWith("/profile") ?
									<div className="overflow-hidden">
										<p className="font-bold text-xl truncate">{user && user.name}</p>
										<p className="text-sm text-ink-gray dark:text-ink-slate">{user && user.posts} posts</p>
									</div>
									:
									<span className="font-bold text-xl">{pathname[1].toUpperCase() + pathname.slice(2)}</span>

					}
				</div>
				{menuItems && <NavMenu items={menuItems} />}
			</nav>
		</header>
	);
}

export default TopHeader;