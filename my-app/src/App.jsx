import Navbar from "./Navbar"

function App() {

  return (
    <>
      <div className="dark:bg-dark-bg dark:text-white">
        <div className="flex">
          <Navbar />
          <div className="sm:ml-20 lg:w-1/3 xl:ml-0">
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
