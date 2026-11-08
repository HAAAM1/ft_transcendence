import Post from "./Post";
import TopHeader from "./TopHeader";

function Explore() {
    return (
        <>
            <div className="w-full sm:max-w-150 border-x border-rule-light dark:border-rule-dim ">
                <TopHeader />
                <Post />
                <Post />
            </div>
            <div className="lg:min-w-88 hidden min-[940px]:block"></div>
        </>
    );
}

export default Explore;