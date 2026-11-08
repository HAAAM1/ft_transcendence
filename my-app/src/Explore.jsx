import Post from "./Post";
import TopHeader from "./TopHeader";

function Explore() {
    return (
        <div className="w-full max-w-150 border-x border-rule-light dark:border-rule-dim ">
            <TopHeader />
            <Post/>
            <Post/>
        </div>
    );
}

export default Explore;