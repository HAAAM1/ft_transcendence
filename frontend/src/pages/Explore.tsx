import { Link, useSearchParams } from "react-router";
import { useTranslation } from "react-i18next";
import { useSearchPost } from "../hooks/posts";
import { useGetProfiles } from "../hooks/profile";
import { useLayoutContext } from "../layouts/AppLayout";
import PostList from "../features/posts/components/PostList";
import Avatar from "../components/ui/Avatar";
import SearchBar from "../components/ui/SearchBar";
import MobileNavTrigger from "../components/layout/MobileNavTrigger";
import NavMenu from "../components/layout/NavMenu";

function Explore() {
    const { t } = useTranslation("search");
    const [params, setParams] = useSearchParams();
    const search = params.get("search")?.trim() ?? "";
    const profiles = params.get("tab") === "profiles";
    const validSearch = search && !search.includes("\0");
    const posts = useSearchPost(!profiles && validSearch ? search : "");

    function changeTab(index: number) {
        if (profiles === (index === 1)) return;
        const next = new URLSearchParams(params);
        if (index === 1) next.set("tab", "profiles");
        else next.delete("tab");
        setParams(next);
    }

    return (
        <div tabIndex={0} className="w-full sm:w-150 min-w-0 border-x border-rule-light dark:border-rule-dim">
            <header className="sticky top-0 bg-light-bg dark:bg-dark-bg border-b border-inherit z-10">
                <div className="flex items-center gap-4 px-2 pt-2">
                    <div className="sm:hidden">
                        <MobileNavTrigger />
                    </div>
                    <SearchBar key={search} initialSearch={search} profiles={profiles} />
                </div>
                <NavMenu items={[t("posts"), t("profiles")]} id={profiles ? 1 : 0} onSetId={changeTab} />
            </header>
            {validSearch && (profiles ? (
                <ProfileResults search={search} />
            ) : (
                <>
                    <PostList query={posts} errorMessage={t("error")} />
                    {posts.isSuccess && posts.data?.length === 0 && (
                        <p role="status" className="p-6 text-center text-ink-gray dark:text-ink-slate">{t("no_posts")}</p>
                    )}
                </>
            ))}
        </div>
    );
}

function ProfileResults({ search }: { search: string }) {
    const { t } = useTranslation(["search", "bookmarks", "friends"]);
    const { onlineById } = useLayoutContext();
    const profiles = useGetProfiles(search, 20);

    if (profiles.isPending) {
        return <p role="status" className="p-6 text-center">{t("friends:loading")}</p>;
    }

    return (
        <>
            {profiles.isSuccess && profiles.data?.length === 0 && (
                <p role="status" className="p-6 text-center text-ink-gray dark:text-ink-slate">{t("no_profiles")}</p>
            )}
            <ul className="divide-y divide-rule-light dark:divide-rule-dim">
                {profiles.data?.map(profile => (
                    <li key={profile.account_id}>
                        <Link to={`/profile/${profile.account_id}`} className="pill flex items-center gap-3 rounded-none p-4">
                            <Avatar size={48} src={profile.avatar_url} online={onlineById[profile.account_id]} />
                            <span className="h5 truncate">{profile.display_name}</span>
                        </Link>
                    </li>
                ))}
            </ul>
            {profiles.isError && <p role="alert" className="p-4 text-center">{t("error")}</p>}
            {(profiles.hasNextPage || profiles.isError) && (
                <button type="button" className="btn-outline block mx-auto my-4 disabled:opacity-50"
                    disabled={profiles.isFetching}
                    onClick={() => profiles.isError && !profiles.isFetchNextPageError ? profiles.refetch() : profiles.fetchNextPage()}>
                    {profiles.isFetching ? t("friends:loading") : profiles.isError ? t("bookmarks:retry") : t("bookmarks:more")}
                </button>
            )}
        </>
    );
}

export default Explore;
