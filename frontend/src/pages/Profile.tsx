import { useRevalidator, type ClientLoaderFunctionArgs } from "react-router";
import type { ProfileRead } from "../client";
import { profileQuery } from "../hooks/profile";
import { queryClient } from "../queryClient";
import BackButton from "../components/ui/BackButton";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { useGetProfilePosts } from "../hooks/posts";
import Post from "../features/posts/components/Post";
import SearchBar from "../components/ui/SearchBar";
import NavMenu from "../components/layout/NavMenu";
import Avatar from "../components/ui/Avatar";
import { useTranslation } from "react-i18next";
import { ChatCircleIcon as ChatCircle } from "@phosphor-icons/react";

export async function clientLoader({ params }: ClientLoaderFunctionArgs) {
    // AppLayout redirects the old /profile URL after checking the session.
    if (!params.id) return null;

    const id = Number(params.id);
    if (!Number.isSafeInteger(id) || id < 1 || String(id) !== params.id) {
        throw new Response("Invalid profile ID", { status: 404 });
    }

    const { data } = await queryClient.fetchQuery(profileQuery(id));
    return data;
}

export default function Profile({ loaderData }: { loaderData: ProfileRead | null }) {
    if (!loaderData) return <LoadingSpinner />;
    return <ProfileContent profile={loaderData} />;
}

function ProfileContent({ profile }: { profile: ProfileRead }) {
    const { data: posts, isError } = useGetProfilePosts(profile.account_id);
    const { t } = useTranslation("profile");

    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 max-w-full border-x border-rule-light dark:border-rule-dim">
                <header className="flex items-center sticky top-0 bg-light-bg dark:bg-dark-bg border-b border-inherit p-4 py-2 z-10">
                    <BackButton />
                    <div className="min-w-0">
                        <h2 className="h2 truncate">{profile.display_name}</h2>
                        <span className="h6 text-ink-gray dark:text-ink-slate">0 posts</span>
                    </div>
                </header>
                <div className="p-4 flex flex-col text-sm border-inherit" >
                    <div className="flex items-center mb-4 sm:mb-0">
                        <Avatar size={100} src={profile.avatar_url} />
                        <div className="flex flex-col ms-4">
                            <h1 className="h1 mb-1">{profile.display_name}</h1>
                            <p className="flex font-bold text-sm text-ink-gray dark:text-ink-slate">
                                <span className="text-sm">Location</span>
                            </p>
                        </div>
                    </div>
                    <div className="flex gap-2 justify-end w-full border-inherit">
                        <button className="flex justify-center  items-center flex-1 sm:flex-none pill border-2 border-inherit">
                            <ChatCircle size={25} />
                            <span className="ms-1 font-bold">{t("message")}</span>
                        </button>
                        {/* <button className="flex justify-center items-center  flex-1 sm:flex-none btn py-2">
                            <UserPlus size={25} weight="bold" className="me-1" />
                            <span>{t("add_friend")}</span>
                        </button> */}
                        {/* <button className="flex-1 sm:flex-none btn-outline border-inherit text-ink-gray dark:text-ink-slate \
                        bg-inherit">{t("requested")}</button> */}
                        {/* <button className="flex items-center flex-1 sm:flex-none btn bg-ink-red me-1 py-2">
                            <UserMinus size={25} weight="bold" className="me-1" />
                            <span>{t("remove_friend")}</span>
                        </button> */}
                        <button className="flex-1 sm:flex-none btn py-1">{t("edit_profile")}</button>
                    </div>
                </div>
                <div className="p-4">
                    <p>{profile.bio}</p>
                    <div className="mt-4">
                        <a className="font-bold" href="#">0 <span className="font-normal text-ink-gray dark:text-ink-slate">Friends</span></a>
                    </div>
                </div>
                <NavMenu items={[t("posts"), t("comments"), t("likes")]} />
                <section>
                    {isError && <p role="alert">Could not load posts.</p>}
                    {posts?.map(post => <Post key={post.id} post={post} />)}
                </section>
            </div>
            <SearchBar />
        </>
    );
}

export function ErrorBoundary() {
    const { revalidate, state } = useRevalidator();
    if (state === "loading") return <LoadingSpinner />;
    return (
        <>
            <section className="w-full sm:w-150 p-6 text-center  border-x border-rule-light dark:border-rule-dim">
                <p role="alert">Could not load this profile.</p>
                <button className="btn mt-3" disabled={state !== "idle"} onClick={() => revalidate()}>
                    Try again
                </button>
            </section>
            <SearchBar />
        </>
    );
}
