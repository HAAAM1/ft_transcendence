import siteLogo from '../assets/logo.png'

function TopHeader() {
	return (
		<header className="bg-white dark:bg-dark-bg sticky top-0 border-b border-rule-light dark:border-rule-dim">
			<nav>
				<div className="flex justify-center p-3 sm:hidden">
					<a href="#">
						<img src={siteLogo} alt="twitter-logo" className="w-6 h-6" />
					</a>
				</div>
				<ul className="flex text-center p-2">
					<li className="w-1/2"><a href="#" className="block p-3">For you</a></li>
					<li className="w-1/2"><a href="#" className="block p-3">Following</a></li>
				</ul>
			</nav>
		</header>
	);
}

export default TopHeader;