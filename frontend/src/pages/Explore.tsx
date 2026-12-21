import { Form, useSearchParams } from "react-router";
import { useSearchPost } from "../hooks/posts";
import PostList from "../features/posts/components/PostList";
import SearchBar from "../components/ui/SearchBar";
import MobileNavTrigger from "../components/layout/MobileNavTrigger";

function Explore() {
    const [params] = useSearchParams();
    const posts = useSearchPost(params.get("search") ?? "");
    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 border-x border-rule-light dark:border-rule-dim">
                <header className="flex items-center gap-4 sticky top-0 bg-light-bg dark:bg-dark-bg p-2 border-b border-inherit z-10">
                    <div className="sm:hidden">
                        <MobileNavTrigger />
                    </div>
                    <Form className="w-full" role="search">
                        <SearchBar />
                    </Form>
                </header>
                <PostList query={posts} />
            </div>
            <aside className="min-w-70 hidden 2md:block mx-3"></aside>
        </>
    );
}

export default Explore;