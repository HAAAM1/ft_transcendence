import { useTranslation } from "react-i18next";
import TopHeader from "../components/layout/TopHeader";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import SearchBar from "../components/ui/SearchBar";
import Post from "../features/posts/components/Post";
import { useGetBookmarkedPosts } from "../hooks/posts";

function Bookmarks()
{
  const { t } = useTranslation(["bookmarks", "sidenavbar"]);
  const { data, isPending, isError, isFetching, isFetchNextPageError,
    hasNextPage, fetchNextPage, refetch } = useGetBookmarkedPosts();

  return (
    <>
      <div className="w-full sm:w-150 max-w-full border-x border-rule-light dark:border-rule-dim">
        <TopHeader title={t("sidenavbar:Bookmarks")} />
        {isPending && <LoadingSpinner />}
        {data?.map(post => <Post key={post.id} post={post} />)}
        {!isError && data?.length === 0 && (
          <p className="p-6 text-center break-normal text-ink-gray dark:text-ink-slate">{t("empty")}</p>
        )}
        {isError && <p role="alert" className="p-3 text-center">{t("error")}</p>}
        {(isError || hasNextPage) && (
          <button
            type="button"
            className="btn-outline block mx-auto my-4 disabled:opacity-50"
            disabled={isFetching}
            onClick={() => isError && !isFetchNextPageError ? refetch() : fetchNextPage()}
          >
            {t(isError ? "retry" : "more")}
          </button>
        )}
      </div>
      <SearchBar />
    </>
  );
}

export default Bookmarks;
