import Navbar from "./Navbar"

function App() {

  return (
    <>
      <div className="dark:bg-black dark:text-white">
        <div className="relative flex">
          <Navbar />
			<div className="ml-14 xl:ml-0 lg:w-3/5">
			<img src="../public/img.png" />
			<img src="../public/img.png" />
			<img src="../public/img.png" />
			<img src="../public/img.png" />
			</div>
        </div>
      </div>
    </>
  )
}

export default App
