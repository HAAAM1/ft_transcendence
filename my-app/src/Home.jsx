import TopHeader from "./TopHeader"
import Post from "./Post"
import SearchBar from "./SearchBar";

function Home() {
    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 max-w-full border-x border-rule-light dark:border-rule-dim">
                <TopHeader menuItems={["For you", "Following"]} />
                <Post />
                <Post />
            </div>
            <SearchBar />
        </>

    );
}

export default Home;