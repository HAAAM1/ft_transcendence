import BackButton from "../components/ui/BackButton";
import Post from "../features/posts/components/Post";
import SearchBar from "../components/ui/SearchBar";
import MobileNavTrigger from "../components/layout/MobileNavTrigger";

function Explore() {
    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 border-x border-rule-light dark:border-rule-dim">
                <header className="flex items-center gap-4 sticky top-0 bg-light-bg dark:bg-dark-bg p-2 border-b border-inherit z-10">
                    <div className="sm:hidden">
                        <MobileNavTrigger />
                    </div>
                    <SearchBar />
                </header>
                <Post />
                <Post />
            </div>
            <aside className="min-w-70 hidden 2md:block mx-3"></aside>
        </>
    );
}

export default Explore;