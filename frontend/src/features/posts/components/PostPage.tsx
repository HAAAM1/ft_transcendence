import Post from "./Post";
import { useQuery } from "@tanstack/react-query";
import { getPostOptions } from "../../../client/@tanstack/react-query.gen";
import { useLocation, useParams } from "react-router";
import SearchBar from "../../../components/ui/SearchBar";
import TopHeader from "../../../components/layout/TopHeader";
import CreatePostComment from "./CreatePostComment";

function PostPage() {
    const { id } = useParams();
    const { data: post, isError } = useQuery(getPostOptions({ path: { post_id: Number(id) } }));
    const location = useLocation();
    const shouldFocusComment = Boolean(location.state?.focusComment);
    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 max-w-full border-x border-rule-light dark:border-rule-dim">
                <TopHeader title="Post" />
                {isError && <p role="alert">Could not load post.</p>}
                {post && (
                    <>
                        <Post post={post} />
                        <CreatePostComment autoFocus={shouldFocusComment} />
                    </>
                )}
            </div>
            <SearchBar />
        </>
    );
}

export default PostPage;