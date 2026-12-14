import { useState, type FormEvent } from "react";
import { Outlet } from "react-router";

import { FooSdk, type AccountRead } from "../client";

const client = new FooSdk();

function CreateAccountForm() {
  const [pending, setPending] = useState(false);
  const [message, setMessage] = useState("");

  async function createAccount(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const fields = new FormData(form);
    setPending(true);
    setMessage("");
    try {
      const result = await client.createAccountAccountsPost({
        body: {
          email: String(fields.get("email")),
          password: String(fields.get("password")),
          display_name: String(fields.get("display_name")),
        },
      });
      if (!result.response?.ok) {
        setMessage("Could not create the account.");
        return;
      }
      form.reset();
      setMessage("Account created.");
    } catch {
      setMessage("Could not reach the account service.");
    } finally {
      setPending(false);
    }
  }

  const inputClass = "rounded border border-current/30 px-3 py-2";
  return (
    <form onSubmit={createAccount} className="grid max-w-sm gap-4">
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
      <p role="status">{message}</p>
    </form>
  );
}

function MyProfile() {
  const [account, setAccount] = useState<AccountRead | null>(null);
  const [pending, setPending] = useState(false);
  const [message, setMessage] = useState("");

  async function fetchAccount() {
    setAccount(null);
    setMessage("");
    setPending(true);
    try {
      const { data, response } = await client.readCurrentAccountAccountsMeGet({
        credentials: "include",
      });
      if (response?.ok && data) {
        setAccount(data);
      } else {
        setMessage(response?.status === 401 ? "Log in to view your account." : "Could not load your account.");
      }
    } catch {
      setMessage("Could not reach the account service.");
    } finally {
      setPending(false);
    }
  }

  return (
    <div className="grid max-w-sm gap-4">
      <button type="button" onClick={fetchAccount} disabled={pending} className="justify-self-start rounded bg-ink-black px-4 py-2 text-white disabled:opacity-60">
        {pending ? "Loading account…" : "Fetch account"}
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
          </article>
        )}
      </div>
    </div>
  );
}

function Login() {
  const [pending, setPending] = useState(false);
  const [message, setMessage] = useState("");

  async function logIn(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const fields = new FormData(form);
    setPending(true);
    setMessage("");
    try {
      const { response } = await client.createSessionRouteSessionsPost({
        credentials: "include",
        body: {
          email: String(fields.get("email")),
          password: String(fields.get("password")),
        },
      });
      if (response?.ok) {
        form.reset();
        setMessage("Logged in.");
      } else if (response?.status === 401) {
        setMessage("Incorrect email or password.");
      } else {
        setMessage("Could not log in. Please try again.");
      }
    } catch {
      setMessage("Could not reach the login service.");
    } finally {
      setPending(false);
    }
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
      <button type="submit" disabled={pending} className="rounded bg-ink-black px-4 py-2 text-white disabled:opacity-60">
        {pending ? "Logging in…" : "Log in"}
      </button>
      <p role="status">{message}</p>
    </form>
  );
}

const tabs = [
  { id: "create-account", label: "Create account", Panel: CreateAccountForm },
  { id: "Login", label: "Login", Panel: Login },
  { id: "my profile", label: "Fetch Account", Panel:  MyProfile},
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
          {(id !== "my profile" || activeTab === id) && <Panel />}
        </section>
      ))}
      <Outlet />
    </main>
  );
}
