import { useQueryClient } from "@tanstack/react-query";
import { useState, type SubmitEvent } from "react";
import { Outlet } from "react-router";

import type { ProfileRead } from "../client";
import { useCreateAccount, useCurrentAccount, useDeleteAccount } from "../hooks/accounts";
import { useGetProfile, useGetProfiles } from "../hooks/profile";
import { useLogin, useLogout } from "../hooks/sessions";

function requestErrorMessage(error: unknown, fallback: string): string {
  if (error instanceof Error) return error.message;
  if (!error || typeof error !== "object" || !("detail" in error)) return fallback;

  const { detail } = error;
  if (typeof detail === "string") return detail;
  if (!Array.isArray(detail)) return fallback;

  const messages = detail.flatMap((item: unknown) =>
    item && typeof item === "object" && "msg" in item ? [String(item.msg)] : []
  );
  return messages.join(", ") || fallback;
}

function CreateAccountForm() {
  const { mutate, isPending: pending } = useCreateAccount();

  function createAccount1(event: SubmitEvent<HTMLFormElement>) {
	  event.preventDefault()
	  const data = new FormData(event.currentTarget);
	  mutate({
			display_name : String(data.get("display_name") ?? ""),
			email : String(data.get("email")),
			password : String(data.get("password"))
		}
	  )
  }
  const inputClass = "rounded border border-current/30 px-3 py-2";
  return (
    <form onSubmit={createAccount1} className="grid max-w-sm gap-4">
      <label className="grid gap-1">
        Email
        <input className={inputClass} type="email" name="email" autoComplete="email" required />
      </label>
      <label className="grid gap-1">
        Password
        <input className={inputClass} type="password" name="password" autoComplete="new-password" required />
      </label>
      <label className="grid gap-1">
        Display name
        <input className={inputClass} name="display_name" autoComplete="nickname" required />
      </label>
      <button type="submit" disabled={pending} className="rounded bg-ink-black px-4 py-2 text-white disabled:opacity-60">
        {pending ? "Creating account…" : "Create account"}
      </button>
    </form>
  );
}

function MyProfile() {
  const queryClient = useQueryClient();
  const { data, isFetching, isError, refetch } = useCurrentAccount();
  const deleteAccount = useDeleteAccount();
  const logout = useLogout();
  const account = isError ? undefined : data?.data;
  let message = "";
  if (deleteAccount.isSuccess && !account) {
    message = "Account deleted.";
  } else if (data?.response?.status === 401) {
    message = "Log in to view your account.";
  } else if (isError || (data && !data.response?.ok)) {
    message = "Could not load your account.";
  }

  async function deleteCurrentAccount(accountId: number) {
    if (!window.confirm("Permanently delete your account?")) return;

    try {
      await deleteAccount.mutateAsync(accountId);
    } catch {
      return; // The delete hook shows the request error.
    }

    await queryClient.resetQueries({ queryKey: ["user"], exact: true });
  }

  return (
    <div className="grid max-w-sm gap-4">
      <button type="button" onClick={() => void refetch()} disabled={isFetching} className="justify-self-start rounded bg-ink-black px-4 py-2 text-white disabled:opacity-60">
        {isFetching ? "Loading account…" : "Fetch account"}
      </button>
      <div aria-live="polite">
        {message && <p>{message}</p>}
        {account && (
          <article className="rounded-xl border border-current/15 bg-white p-5 shadow-sm">
            <h2 className="break-words text-xl font-semibold">{account.profile.display_name}</h2>
            <p className="break-words">{account.email}</p>
            {account.profile.bio && <p className="mt-3 whitespace-pre-wrap break-words">{account.profile.bio}</p>}
            <dl className="mt-4 grid grid-cols-[auto_1fr] gap-x-4 gap-y-2 border-t border-current/15 pt-4 text-sm">
              <dt>Account ID</dt><dd>{account.id}</dd>
              <dt>Role</dt><dd>{account.role?.name ?? "Unassigned"}</dd>
              <dt>Joined</dt><dd><time dateTime={account.created_at}>{new Date(account.created_at).toLocaleDateString()}</time></dd>
            </dl>
            <button
              type="button"
              className="mt-4 rounded px-3 py-2 font-semibold text-red-700 dark:text-red-300 disabled:opacity-60"
              disabled={isFetching || deleteAccount.isPending || logout.isPending}
              onClick={() => void deleteCurrentAccount(account.id)}
            >
              {deleteAccount.isPending ? "Deleting account…" : "Delete account"}
            </button>
            <button
              type="button"
              className="mt-4 rounded px-3 py-2 font-semibold disabled:opacity-60"
              disabled={isFetching || deleteAccount.isPending || logout.isPending}
              onClick={() => logout.mutate(undefined, { onSuccess: () => void refetch() })}
            >
              {logout.isPending ? "Logging out…" : "Log out"}
            </button>
          </article>
        )}
        {logout.isError && <p role="alert">{requestErrorMessage(logout.error, "Could not log out.")}</p>}
      </div>
    </div>
  );
}

function Login() {
  const login = useLogin();

  function logIn(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    const fields = new FormData(event.currentTarget);
    login.mutate({
      email: String(fields.get("email")),
      password: String(fields.get("password")),
    });
  }
  const inputClass = "rounded border border-current/30 px-3 py-2";
  return (
    <form onSubmit={logIn} className="grid max-w-sm gap-4">
      <label className="grid gap-1">
        Email
        <input className={inputClass} type="email" name="email" autoComplete="username" required />
      </label>
      <label className="grid gap-1">
        Password
        <input className={inputClass} type="password" name="password" autoComplete="current-password" required />
      </label>
      <button type="submit" disabled={login.isPending} className="rounded bg-ink-black px-4 py-2 text-white disabled:opacity-60">
        {login.isPending ? "Logging in…" : "Log in"}
      </button>
      <p role="status">
        {login.isError && requestErrorMessage(login.error, "Could not log in.")}
      </p>
    </form>
  );
}

function ProfileDetails({ accountId }: { accountId: number }) {
  const profile = useGetProfile(accountId);

  if (profile.isPending) return <p role="status">Loading profile…</p>;
  if (profile.isError) {
    return <p role="alert">{requestErrorMessage(profile.error, "Could not load the profile.")}</p>;
  }

  const details = profile.data?.data;
  return details && (
    <article className="rounded-xl border border-current/15 p-4">
      <h2 className="font-semibold">{details.display_name}</h2>
      <p>Account ID {details.account_id}</p>
      {details.bio && <p>{details.bio}</p>}
    </article>
  );
}

function ProfileSearchResults({ query }: { query: string }) {
  const search = useGetProfiles(query, 2);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const profilesById = new Map<number, ProfileRead>();
  for (const page of search.data?.pages ?? []) {
    for (const profile of page.data?.profiles ?? []) {
      profilesById.set(profile.account_id, profile);
    }
  }
  const profiles = Array.from(profilesById.values());

  return (
    <div className="grid gap-3">
      {search.isPending && <p role="status">Searching profiles…</p>}
      {search.isError && <p role="alert">{requestErrorMessage(search.error, "Could not load profiles.")}</p>}
      {search.isSuccess && profiles.length === 0 && <p>No matching profiles.</p>}
      {profiles.length > 0 && (
        <ul className="grid gap-2">
          {profiles.map((profile) => (
            <li key={profile.account_id}>
              <button
                type="button"
                className="rounded border border-current/30 px-3 py-2 text-start aria-pressed:font-semibold"
                aria-pressed={selectedId === profile.account_id}
                onClick={() => setSelectedId(profile.account_id)}
              >
                {profile.display_name}
              </button>
            </li>
          ))}
        </ul>
      )}
      {search.hasNextPage && (
        <button
          type="button"
          className="justify-self-start rounded border border-current/30 px-3 py-2 disabled:opacity-60"
          onClick={() => void search.fetchNextPage()}
          disabled={search.isFetching}
        >
          {search.isFetchingNextPage ? "Loading more…" : "Load more"}
        </button>
      )}
      {selectedId !== null && <ProfileDetails key={selectedId} accountId={selectedId} />}
    </div>
  );
}

function SearchProfiles() {
  const [query, setQuery] = useState("");

  function searchProfiles(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    const fields = new FormData(event.currentTarget);
    setQuery(String(fields.get("query") ?? "").trim());
  }

  return (
    <div className="grid max-w-md gap-4">
      <form onSubmit={searchProfiles} className="grid gap-3">
        <label className="grid gap-1">
          Display name
          <input className="rounded border border-current/30 px-3 py-2" name="query" type="search" required />
        </label>
        <button type="submit" className="justify-self-start rounded bg-ink-black px-4 py-2 text-white">
          Search profiles
        </button>
      </form>
      {query && <ProfileSearchResults key={query} query={query} />}
    </div>
  );
}

const tabs = [
  { id: "create-account", label: "Create account", Panel: CreateAccountForm },
  { id: "Login", label: "Login", Panel: Login },
  { id: "my profile", label: "Fetch Account", Panel:  MyProfile},
  { id: "profiles", label: "Search Profiles", Panel: SearchProfiles },
];


export default function LabLayout() {
  const [activeTab, setActiveTab] = useState(tabs[0].id);

  return (
    <main className="grid gap-6 bg-light-bg p-6 text-ink-black">
      <div role="tablist" aria-label="Lab tools" className="flex gap-4 border-b border-current/20">
        {tabs.map(({ id, label }, index) => (
          <button
            key={id}
            id={`tab-${id}`}
            type="button"
            role="tab"
            aria-selected={activeTab === id}
            aria-controls={`panel-${id}`}
            tabIndex={activeTab === id ? 0 : -1}
            className="px-2 py-2 aria-selected:border-b-2"
            onClick={() => setActiveTab(id)}
            onKeyDown={(event) => {
              const positions: Record<string, number> = {
                ArrowRight: (index + 1) % tabs.length,
                ArrowLeft: (index - 1 + tabs.length) % tabs.length,
                Home: 0,
                End: tabs.length - 1,
              };
              const next = tabs[positions[event.key]];
              if (next) {
                event.preventDefault();
                setActiveTab(next.id);
                document.getElementById(`tab-${next.id}`)?.focus();
              }
            }}
          >
            {label}
          </button>
        ))}
      </div>
      {tabs.map(({ id, Panel }) => (
        <section key={id} id={`panel-${id}`} role="tabpanel" aria-labelledby={`tab-${id}`} hidden={activeTab !== id}>
          {((id !== "my profile" && id !== "profiles") || activeTab === id) && <Panel />}
        </section>
      ))}
      <Outlet />
    </main>
  );
}
