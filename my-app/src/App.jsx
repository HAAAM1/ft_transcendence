import BottomNavbar from "./BottomNavbar"
import SideNavbar from "./SideNavbar"
import Home from "./Home"
import { Routes, Route } from 'react-router-dom';

function App() {
	return (
		<>
			<div className="flex min-[1080px]:justify-center min-h-screen dark:bg-dark-bg dark:text-white">
				<SideNavbar />
				<main className="flex w-full sm:ml-20 lg:w-2/3 xl:ml-0">
					<Routes>
						<Route path="/" element={<Home />} />
					</Routes>
				</main>
				<BottomNavbar />
			</div>
		</>
	)
}

export default App
