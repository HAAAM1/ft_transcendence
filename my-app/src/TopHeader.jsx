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
		<header className="flex items-center bg-light-bg dark:bg-dark-bg sticky top-0 border-b border-rule-light dark:border-rule-dim z-10 min-h-19">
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
									<h3 className="h3">Chat</h3>
									<SearchBar />
								</div>
								:
								pathname.startsWith("/profile") ?
									<div className="overflow-hidden">
										<h3 className="h3 truncate">{user && user.name}</h3>
										<span className="text-sm text-ink-gray dark:text-ink-slate">{user && user.posts} posts</span>
									</div>
									:
									title ?
										<div className="flex items-center">
											<BackButton />
											<h3 className="h3">{title || pathname[1].toUpperCase() + pathname.slice(2)}</h3>
										</div>
										:
										<h3 className="h3">{title || pathname[1].toUpperCase() + pathname.slice(2)}</h3>

					}
				</div>
				{menuItems && <NavMenu items={menuItems} onSetId={onSetId} id={id} />}
			</nav>
		</header>
	);
}

export default TopHeader;