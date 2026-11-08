import BottomNavbar from "./BottomNavbar"
import SideNavbar from "./SideNavbar"
import Home from "./Home"
import { Routes, Route } from 'react-router-dom';
import Explore from "./Explore";

function App() {
	return (
		<>
			<div className="flex justify-center min-h-screen bg-light-bg text-ink-black dark:bg-dark-bg dark:text-ink-white">
				<SideNavbar />
				<main className="flex w-full sm:ml-20 xl:w-2/3 xl:ml-0">
					<Routes>
						<Route path="/" element={<Home />} />
						<Route path="/explore" element={<Explore />} />
					</Routes>
				</main>
				<BottomNavbar />
			</div>
		</>
	)
}

export default App
