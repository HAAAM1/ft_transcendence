import siteLogo from '../assets/logo.png'

function TopHeader() {
	const liStyle = "block py-4 hover:bg-slate-200 focus:bg-slate-200 dark:hover:bg-slate-800 dark:focus:bg-slate-800 transition-colors";

	return (
		<header className="bg-white dark:bg-dark-bg sticky top-0 border-b border-rule-light dark:border-rule-dim">
			<nav>
				<div className="flex justify-center p-3 sm:hidden">
					<a href="#">
						<img src={siteLogo} alt="twitter-logo" className="w-6" />
					</a>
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