import { useLocation } from 'react-router-dom';
import SearchBar from './SearchBar';
import Logo from './Logo';
import NavMenu from './NavMenu';
import BackButton from './BackButton';

function TopHeader({ user, menuItems, onSetId, id, title }) {
	const location = useLocation();
	const { pathname } = location;
	const isHome = pathname === "/";
	const divStyle = isHome ? "sm:hidden justify-center" : "";

	return (
		<header className="flex bg-light-bg dark:bg-dark-bg sticky top-0 border-b border-rule-light dark:border-rule-dim z-10">
			<nav className="w-full">
				<div className={`flex p-4 ${divStyle}`}>
					{pathname === "/explore" ?
						<SearchBar />
						:
						isHome ?
							<Logo />
							:
							pathname.startsWith("/chat") ?
								<div className="w-full">
									<h2 className="h2">Chat</h2>
									<SearchBar />
								</div>
								:
								pathname.startsWith("/profile") ?
									<div className="overflow-hidden">
										<h2 className="h2 truncate">{user && user.name}</h2>
										<span className="text-sm text-ink-gray dark:text-ink-slate">{user && user.posts} posts</span>
									</div>
									:
									title ?
										<div className="flex items-center">
											<BackButton />
											<h2 className="h2">{title || pathname[1].toUpperCase() + pathname.slice(2)}</h2>
										</div>
										:
										<h2 className="h2">{title || pathname[1].toUpperCase() + pathname.slice(2)}</h2>

					}
				</div>
				{menuItems && <NavMenu items={menuItems} onSetId={onSetId} id={id} />}
			</nav>
		</header>
	);
}

export default TopHeader;