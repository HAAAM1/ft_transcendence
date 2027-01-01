import { NavLink } from 'react-router';
import { useLocation } from 'react-router';
import { useTranslation } from "react-i18next";
import { HouseIcon as House, MagnifyingGlassIcon as MagnifyingGlass, BellIcon as Bell, UsersIcon as Users, ChatCircleIcon as ChatCircle, NotePencilIcon as NotePencil } from "@phosphor-icons/react";
import type { IconWeight } from "@phosphor-icons/react";

interface BottomNavbarProps {
	unread: number;
	unreadMessages: number;
	onOpenPopup: () => void;
}

function BottomNavbar({ onOpenPopup, unread, unreadMessages }: BottomNavbarProps)
{
  const { t } = useTranslation("sidenavbar");
  const menuItems: { name: string; icon: typeof House; path: string; activeWeight?: IconWeight; count?: number }[] = [
    { name: t("Home"), icon: House, path: "/" },
    { name: t("Explore"), icon: MagnifyingGlass, path: "/explore", activeWeight: "bold" },
    { name: t("Notifications"), icon: Bell, path: "/notifications", count: unread },
    { name: t("Friends"), icon: Users, path: "/friends" },
    { name: t("Chat"), icon: ChatCircle, path: "/chat", count: unreadMessages },
  ];

  const { pathname } = useLocation();
  const style = pathname.startsWith("/chat/conversation/") ? "hidden" : "";

  return (
    <nav className={`fixed bottom-0 w-full bg-light-bg dark:bg-dark-bg border-t border-rule-light dark:border-rule-dim ${style} sm:hidden`}>
      <ul className="flex justify-around items-center">
        {menuItems.map((item, index) => (
          <li key={index}>
            <NavLink aria-label={item.count ? `${item.name} (${item.count})` : item.name} key={item.path} to={item.path} end={item.path === "/"}>
              {({ isActive }) => (
                <div className={`p-3 pill ${isActive ? "text-primary" : ""}`}>
                  <span className="relative block">
                    <item.icon size={30} weight={isActive ? (item.activeWeight ?? "fill") : "regular"} />
                    {!!item.count && (
                      <span className="absolute -top-1 -end-1 rounded-full bg-primary px-1 text-xs font-bold text-white">
                        {item.count > 99 ? "99+" : item.count}
                      </span>
                    )}
                  </span>
                </div>
              )}
            </NavLink>
          </li>
        ))}
      </ul>
      <button onClick={onOpenPopup} className={`fixed bottom-18 inset-e-5 fab p-3 ${pathname.startsWith("/chat") ? "hidden" : ""}`}>
        <NotePencil size={30} />
      </button>
    </nav>
  );
}

export default BottomNavbar;
