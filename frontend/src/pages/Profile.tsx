import { Link, useRevalidator, useRouteLoaderData, type ClientLoaderFunctionArgs } from "react-router";
import type { ProfileRead } from "../client";
import { useSendFriendRequest } from "../hooks/friends";
import useRemoveFriend from "../hooks/useRemoveFriend";
import { profileQuery } from "../hooks/profile";
import { queryClient } from "../queryClient";
import BackButton from "../components/ui/BackButton";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { useGetProfilePosts } from "../hooks/posts";
import PostList from "../features/posts/components/PostList";
import SearchBar from "../components/ui/SearchBar";
import NavMenu from "../components/layout/NavMenu";
import Avatar from "../components/ui/Avatar";
import { useTranslation } from "react-i18next";
import { ChatCircleIcon as ChatCircle, UserPlusIcon as UserPlus, UserMinusIcon as UserMinus } from "@phosphor-icons/react";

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

function ProfileContent({ profile }: { profile: ProfileRead }) {
    const posts = useGetProfilePosts(profile.account_id);
    const { t } = useTranslation("profile");
    const accountId = useRouteLoaderData<number>("layouts/AppLayout");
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
                        <div className="ms-4">
                            <h1 className="h1 mb-1">{profile.display_name}</h1>
                        </div>
                    </div>
                    <div className="flex gap-2 justify-end w-full border-inherit">
                        <button className="flex justify-center  items-center flex-1 sm:flex-none pill border-2 border-inherit">
                            <ChatCircle size={25} />
                            <span className="ms-1 font-bold">{t("message")}</span>
                        </button>
                        {accountId === profile.account_id ? (
                            <Link to="/settings/profile" className="flex-1 sm:flex-none flex items-center btn py-1">{t("edit_profile")}</Link>
                        ) : (
                            <FriendButton key={profile.account_id} profile={profile} />
                        )}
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
                    <PostList query={posts} />
                </section>
            </div>
            <SearchBar />
        </>
    );
}

function FriendButton({ profile }: { profile: ProfileRead })
{
  const { t } = useTranslation("profile");
  const request = useSendFriendRequest();

  if (profile.friendship_status === "accepted")
  {
    return <RemoveFriendButton friendId={profile.account_id} />;
  }

  if (profile.friendship_direction === "received")
  {
    return null;
  }

  if (profile.friendship_status === "pending" || request.isSuccess)
  {
    return (
      <button disabled className="flex-1 sm:flex-none btn-outline border-inherit text-ink-gray dark:text-ink-slate">
        {t("requested")}
      </button>
    );
  }

  function handleAddFriend()
  {
    request.mutate(profile.account_id, {
      onSuccess: () => queryClient.invalidateQueries({ queryKey: profileQuery(profile.account_id).queryKey }),
    });
  }

  return (
    <button
      type="button"
      onClick={handleAddFriend}
      disabled={request.isPending}
      className="flex justify-center items-center flex-1 sm:flex-none btn py-2 disabled:opacity-50"
    >
      <UserPlus size={25} weight="bold" className="me-1" />
      <span>{t("add_friend")}</span>
    </button>
  );
}

function RemoveFriendButton({ friendId }: { friendId: number })
{
  const { t } = useTranslation("profile");
  const { mutate, isPending } = useRemoveFriend(friendId);
  const { revalidate, state } = useRevalidator();

  return (
    <button
      type="button"
      disabled={isPending || state === "loading"}
      onClick={() => mutate(undefined, { onSettled: () => revalidate() })}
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
