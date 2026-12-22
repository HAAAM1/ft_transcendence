import { Outlet } from "react-router";

export default function AuthLayout() {
  return (
    <main className="flex justify-center items-center bg-light-bg text-ink-black min-h-screen">
      <Outlet />
    </main>
  );
}
