import Navbar from "./Navbar"

function App() {

  return (
    <>
      <div className="dark:bg-black dark:text-white">
        <div className="flex">
          <Navbar />
          <div className="sm:ml-14 xl:ml-0 lg:w-3/5">
            <img src="img.png" />
            <img src="img.png" />
            <img src="img.png" />
            <img src="img.png" />
          </div>
        </div>
      </div>
    </>
  )
}

export default App
