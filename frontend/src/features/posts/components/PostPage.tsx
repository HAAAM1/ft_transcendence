import Post from "./Post";
import { useLocation } from "react-router";
import SearchBar from "../../../components/ui/SearchBar";
import TopHeader from "../../../components/layout/TopHeader";
import CreatePostComment from "./CreatePostComment";

function PostPage() {
    const location = useLocation();
    const shouldFocusComment = Boolean(location.state?.focusComment);
    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 max-w-full border-x border-rule-light dark:border-rule-dim">
                <TopHeader title="Post" />
                <Post />
                <CreatePostComment autoFocus={shouldFocusComment} />
                <Post isComment={true} />
            </div>
            <SearchBar />
        </>
    );
}

export default PostPage;