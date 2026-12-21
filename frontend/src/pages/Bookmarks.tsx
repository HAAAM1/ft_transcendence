import { useTranslation } from "react-i18next";
import TopHeader from "../components/layout/TopHeader";
import SearchBar from "../components/ui/SearchBar";
import PostList from "../features/posts/components/PostList";
import { useGetBookmarkedPosts } from "../hooks/posts";

function Bookmarks()
{
  const { t } = useTranslation(["bookmarks", "sidenavbar"]);
  const posts = useGetBookmarkedPosts();

  return (
    <>
      <div className="w-full sm:w-150 max-w-full border-x border-rule-light dark:border-rule-dim">
        <TopHeader title={t("sidenavbar:Bookmarks")} />
        <PostList query={posts} errorMessage={t("error")} />
        {!posts.isError && posts.data?.length === 0 && (
          <p className="p-6 text-center break-normal text-ink-gray dark:text-ink-slate">{t("empty")}</p>
        )}
      </div>
      <SearchBar />
    </>
  );
}

export default Bookmarks;
