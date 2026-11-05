import BottomNavbar from "./BottomNavbar"
import SideNavbar from "./SideNavbar"
import TopHeader from "./TopHeader"
import Post from "./Post"
import SearchBar from "./SearchBar"

function App() {
	return (
		<>
			<div className="min-h-screen dark:bg-dark-bg dark:text-white">
				<div className="flex min-[1080px]:justify-center">
					<SideNavbar />
					<main className="flex w-full sm:ml-20 lg:w-2/3 xl:ml-0">
						<div className="max-w-150 border-x border-rule-light dark:border-rule-dim">
							<TopHeader />
							<Post />
							<Post />
						</div>
						<SearchBar />
					</main>
					<BottomNavbar />
				</div>
			</div>
		</>
	)
}

export default App
