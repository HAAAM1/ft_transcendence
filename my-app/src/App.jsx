import BottomNavbar from "./BottomNavbar"
import SideNavbar from "./SideNavbar"
import TopHeader from "./TopHeader"

function App() {

	return (
		<>
			<div className="dark:bg-dark-bg dark:text-white">
				<div className="flex">
					<SideNavbar />
					<div className="sm:ml-20 lg:w-1/3 xl:ml-0">
						{/* <TopHeader /> */}
						<img src="img.png" />
						<img src="img.png" />
						<img src="img.png" />
						<img src="img.png" />
					</div>
					<BottomNavbar />
				</div>
			</div>
		</>
	)
}

export default App
