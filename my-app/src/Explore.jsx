import Post from "./Post";
import TopHeader from "./TopHeader";

function Explore() {
    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 border-x border-rule-light dark:border-rule-dim">
                <TopHeader />
                <Post />
                <Post />
            </div>
            <div className="min-w-70 hidden 2md:block mx-3"></div>
        </>
    );
}

export default Explore;