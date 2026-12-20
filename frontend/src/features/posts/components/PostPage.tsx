import Post from "./Post";
import { useGetPost } from "../../../hooks/posts";
import { useTranslation } from "react-i18next";
import { LoadingSpinner } from "../../../components/ui/LoadingSpinner";
import CommentList from "./CommentList";
import { useLocation, useParams } from "react-router";
import SearchBar from "../../../components/ui/SearchBar";
import TopHeader from "../../../components/layout/TopHeader";
import CreatePostComment from "./CreatePostComment";

function PostPage() {
    const { id } = useParams();
    const { t } = useTranslation("comments");
    const { data: post, isError, isPending } = useGetPost(Number(id));
    const location = useLocation();
    const shouldFocusComment = Boolean(location.state?.focusComment);
    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 max-w-full border-x border-rule-light dark:border-rule-dim">
                <TopHeader title={t("post")} />
                {isPending && <LoadingSpinner />}
                {isError && <p role="alert">{t("postError")}</p>}
                {post && (
                    <>
                        <Post post={post} />
                        <CreatePostComment key={post.id} postId={post.id} autoFocus={shouldFocusComment} />
                        <CommentList postId={post.id} />
                    </>
                )}
            </div>
            <SearchBar />
        </>
    );
}

export default PostPage;