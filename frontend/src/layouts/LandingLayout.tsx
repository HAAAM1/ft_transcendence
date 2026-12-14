import { Outlet } from "react-router";

export default function AuthLayout() {
  return (
    <main className="flex flex-col items-center bg-light-bg text-ink-black h-screen">
      <Outlet />
    </main>
  );
}
