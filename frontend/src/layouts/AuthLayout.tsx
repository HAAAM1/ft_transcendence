import { Outlet } from "react-router";

export default function AuthLayout() {
  return (
    <main className="flex w-100 items-center">
      <Outlet />
    </main>
  );
}
