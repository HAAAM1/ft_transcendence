import Post from "./Post";
import SearchBar from "../../../components/ui/SearchBar";
import TopHeader from "../../../components/layout/TopHeader";
import PostComment from "./PostComment";

function PostPage() {
    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 max-w-full border-x border-rule-light dark:border-rule-dim">
                <TopHeader title="Post" />
                <Post />
                <PostComment />
            </div>
            <SearchBar />
        </>
    );
}

export default PostPage;