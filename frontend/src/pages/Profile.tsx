import { Link, useRevalidator, useRouteLoaderData, useSearchParams, type ClientLoaderFunctionArgs } from "react-router";
import type { ProfileRead } from "../client";
import { useRemoveFriend, useSendFriendRequest } from "../hooks/friends";
import { RequestActions } from "../features/friends/components/RequestList";
import { profileQuery, useGetProfile, useRecordProfileVisit } from "../hooks/profile";
import { queryClient } from "../queryClient";
import BackButton from "../components/ui/BackButton";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { useGetLikedPosts, useGetProfilePosts } from "../hooks/posts";
import { useGetProfileComments } from "../hooks/comments";
import PostList from "../features/posts/components/PostList";
import SearchBar from "../components/ui/SearchBar";
import NavMenu from "../components/layout/NavMenu";
import Avatar from "../components/ui/Avatar";
import { useTranslation } from "react-i18next";
import { useLayoutContext } from "../layouts/AppLayout";
import { ChatCircleIcon as ChatCircle, EyeIcon, UserPlusIcon as UserPlus, UserMinusIcon as UserMinus } from "@phosphor-icons/react";

export async function clientLoader({ params }: ClientLoaderFunctionArgs) {
    if (!params.id) return null;

    const id = Number(params.id);
    if (!Number.isSafeInteger(id) || id < 1 || String(id) !== params.id) {
        throw new Response("Invalid profile ID", { status: 404 });
    }

    const { data } = await queryClient.query(profileQuery(id));
    return data;
}

export default function Profile({ loaderData }: { loaderData: ProfileRead | null }) {
    if (!loaderData) return <LoadingSpinner />;
    return <ProfileContent profile={loaderData} />;
}

function ProfileContent({ profile: initialProfile }: { profile: ProfileRead }) {
    const { data } = useGetProfile(initialProfile.account_id);
    const profile = data?.data ?? initialProfile;
    const chatPath = profile.conversation_id
        ? `/chat/conversation/${profile.conversation_id}`
        : `/chat/conversation/new?to=${profile.account_id}`;
    const [params, setParams] = useSearchParams();
    const accountId = useRouteLoaderData<number>("layouts/AppLayout");
    const isOwnProfile = accountId === profile.account_id;
    const tabs = isOwnProfile ? ["posts", "comments", "likes", "insights"] : ["posts", "comments", "likes"];
    const tab = Math.max(0, tabs.indexOf(params.get("tab") ?? "posts"));
    const posts = useGetProfilePosts(profile.account_id, tab === 0);
    const comments = useGetProfileComments(profile.account_id, tab === 1);
    const likes = useGetLikedPosts(profile.account_id, 20, tab === 2);
    const activity = tab < 3 ? [posts, comments, likes][tab] : null;
    const { t } = useTranslation(["profile", "chat"]);
    const { onlineById } = useLayoutContext();
    const online = onlineById[profile.account_id];
    useRecordProfileVisit(profile.account_id, accountId);

    function changeTab(index: number) {
        setParams(index === 0 ? {} : { tab: tabs[index] }, { replace: true, preventScrollReset: true });
    }
    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 max-w-full border-x border-rule-light dark:border-rule-dim">
                <header className="flex items-center sticky top-0 bg-light-bg dark:bg-dark-bg border-b border-inherit p-4 py-2 z-10">
                    <BackButton />
                    <div className="min-w-0">
                        <h2 className="h2 truncate">{profile.display_name}</h2>
                        {tab === 0 && posts.isSuccess && !posts.hasNextPage && (
                            <span className="h6 text-ink-gray dark:text-ink-slate">{t("posts", { count: posts.data.length })}</span>
                        )}
                    </div>
                </header>
                <div className="p-4 flex flex-col text-sm border-inherit" >
                    <div className="flex items-center mb-4 sm:mb-0">
                        <Avatar size={100} src={profile.avatar_url} online={online} />
                        <div className="ms-4">
                            <h1 className="h1 mb-1">{profile.display_name}</h1>
                            {online != null && (
                                <p className="text-ink-gray dark:text-ink-slate">{t(online ? "chat:online" : "chat:offline")}</p>
                            )}
                        </div>
                    </div>
                    <div className="flex flex-wrap gap-2 justify-end w-full border-inherit">
                        {accountId === profile.account_id ? (
                            <Link to="/settings/profile" className="flex-1 sm:flex-none flex items-center btn py-1">{t("edit_profile")}</Link>
                        ) : (
                            <>
                                <Link to={chatPath} className="flex justify-center items-center pill border-2 border-inherit">
                                    <ChatCircle size={25} />
                                    <span className="ms-1 font-bold">{t("message")}</span>
                                </Link>
                                <FriendButton key={profile.account_id} profile={profile} />
                            </>
                        )}
                    </div>
                </div>
                <div className="p-4">
                    <p>{profile.bio}</p>
                    <div className="mt-4 flex flex-wrap items-center gap-x-5 gap-y-2">
                        <span className="font-bold">{profile.friends_count ?? 0} <span className="font-normal text-ink-gray dark:text-ink-slate">{profile.friends_count === 1 ? t("friend") : t("friends")}</span></span>
                    </div>
                </div>
                <NavMenu items={tabs.map(name => t(name))} id={tab} onSetId={changeTab} />
                {tab === 3 && isOwnProfile ? (
                    <section aria-label={t("insights")} className="grid grid-cols-1 sm:grid-cols-3 gap-3 p-4">
                        <InsightCard label={t("post_likes")} count={profile.post_likes_count ?? 0} />
                        <InsightCard label={t("post_comments")} count={profile.post_comments_count ?? 0} />
                        <Link to="/notifications?type=profile_visit" className="rounded-xl border border-rule-light dark:border-rule-dim p-4 hover:bg-light-hover dark:hover:bg-dark-hover">
                            <div className="flex items-center gap-2 text-ink-gray dark:text-ink-slate"><EyeIcon size={20} />{t("visits")}</div>
                            <strong className="block mt-2 text-2xl">{profile.visit_count ?? 0}</strong>
                        </Link>
                    </section>
                ) : activity && <section aria-label={t(tabs[tab])}>
                    {activity.isSuccess && activity.data.length === 0 && (
                        <p className="p-6 text-center text-ink-gray dark:text-ink-slate">{t(`empty_${tabs[tab]}`)}</p>
                    )}
                    <PostList query={activity} errorMessage={t("activity_error")} />
                </section>}
            </div>
            <SearchBar />
        </>
    );
}

function InsightCard({ label, count }: { label: string; count: number }) {
    return (
        <div className="rounded-xl border border-rule-light dark:border-rule-dim p-4">
            <div className="text-ink-gray dark:text-ink-slate">{label}</div>
            <strong className="block mt-2 text-2xl">{count}</strong>
        </div>
    );
}

function FriendButton({ profile }: { profile: ProfileRead })
{
  const { t } = useTranslation("profile");
  const request = useSendFriendRequest();

  if (profile.friendship_status === "accepted")
  {
    return <RemoveFriendButton profile={profile} />;
  }

  if (profile.friendship_status === "pending" && profile.friendship_id)
  {
    return <RequestActions friendshipId={profile.friendship_id} profile={profile} />;
  }

  return (
    <button
      type="button"
      onClick={() => request.mutate(profile.account_id)}
      disabled={request.isPending}
      className="flex justify-center items-center flex-1 sm:flex-none btn py-2 disabled:opacity-50"
    >
      <UserPlus size={25} weight="bold" className="me-1" />
      <span>{t("add_friend")}</span>
    </button>
  );
}

function RemoveFriendButton({ profile }: { profile: ProfileRead })
{
  const { t } = useTranslation("profile");
  const { mutate, isPending } = useRemoveFriend(profile);
  return (
    <button
      type="button"
      disabled={isPending}
      onClick={() => mutate()}
      className="flex items-center flex-1 sm:flex-none btn bg-ink-red border-ink-red me-1 py-2 disabled:opacity-50"
    >
      <UserMinus size={25} weight="bold" className="me-1" />
      <span>{t("remove_friend")}</span>
    </button>
  );
}

export function ErrorBoundary({ error }) {
    const { revalidate, state } = useRevalidator();
    return (
        <>
            <section className="w-full sm:w-150 max-w-full border-x border-rule-light dark:border-rule-dim">
                {state === "loading" ? (
                    <LoadingSpinner />
                ) : (
                    <div className="p-6 text-center">
                        <p role="alert">{error.message}</p>
                        <button className="btn mt-3" disabled={state !== "idle"} onClick={() => revalidate()}>
                            Try again
                        </button>
                    </div>
                )}
            </section>
            <SearchBar />
        </>
    );
}
