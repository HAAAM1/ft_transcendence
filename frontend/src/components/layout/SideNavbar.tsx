import LegalLinks from "./LegalLinks";
import { useMyProfilePath } from "../../hooks/profile";
import { NavLink } from "react-router";
import Logo from '../ui/Logo';
import { useLocation } from 'react-router';
import { useTranslation } from 'react-i18next';
import { HouseIcon as House, MagnifyingGlassIcon as MagnifyingGlass, BellIcon as Bell, UsersIcon as Users, ChatCircleIcon as ChatCircle, UserIcon as User, BookmarkSimpleIcon as Bookmark, GearIcon as Gear, NotePencilIcon as NotePencil, SignOutIcon as SignOut } from "@phosphor-icons/react";
import type { IconWeight } from "@phosphor-icons/react";
import { useLogout } from '../../hooks/sessions';
import Avatar from "../ui/Avatar";
import { useCurrentAccount } from "../../hooks/accounts";

interface SideNavbarProps {
	unread: number;
	unreadMessages: number;
	onOpenPopup: () => void;
}

function SideNavbar({ onOpenPopup, unread, unreadMessages }: SideNavbarProps)
{
  const myProfilePath = useMyProfilePath();
  const { data } = useCurrentAccount();
  const { mutate: logout } = useLogout();
  const { pathname } = useLocation();
  const isChat = pathname.startsWith("/chat");
  const style = !isChat ? "xl:me-3" : "";
  const { t } = useTranslation("sidenavbar")
  const menuItems: { name: string; icon: typeof House; path: string; activeWeight?: IconWeight; count?: number }[] = [
    { name: t("Home"), icon: House, path: "/" },
    { name: t("Explore"), icon: MagnifyingGlass, path: "/explore", activeWeight: "bold" },
    { name: t("Notifications"), icon: Bell, path: "/notifications", count: unread },
    { name: t("Friends"), icon: Users, path: "/friends" },
    { name: t("Chat"), icon: ChatCircle, path: "/chat", count: unreadMessages },
    { name: t("Bookmarks"), icon: Bookmark, path: "/bookmarks" },
    { name: t("Profile"), icon: User, path: myProfilePath },
    { name: t("Settings"), icon: Gear, path: "/settings" },
  ];

  return (
    <>
      <div className="sticky top-0 self-start h-dvh hidden sm:flex z-10">
        <nav className={`px-2 flex flex-col justify-between w-20 ${!isChat ? "xl:w-65" : ""} transition-[width] duration-250`}>
          <div className="flex min-h-0 flex-col items-center w-full overflow-y-auto overflow-x-hidden overscroll-contain *:shrink-0">
            <div className={`p-3 mb-3 ${!isChat ? "xl:self-start" : ""}`}>
              <Logo nameClass={isChat ? "hidden" : "hidden xl:inline"} />
            </div>
            <ul className={`${!isChat ? "xl:w-full" : ""}`}>
              {menuItems.map((item, index) => (
                <li key={index} className="mb-1">
                  <NavLink aria-label={item.count ? `${item.name} (${item.count})` : item.name} key={item.path} to={item.path} end={item.path === "/"}>
                    {({ isActive }) => (
                      <div className={`flex items-center p-3 pill ${isActive ? "text-primary" : ""}`}>
                        <span className="relative shrink-0">
                          <item.icon size={30} weight={isActive ? (item.activeWeight ?? "fill") : "regular"} className={style} />
                          {!!item.count && (
                            <span className="absolute -top-1 -inset-e-1 rounded-full bg-primary px-1 text-xs font-bold text-white">
                              {item.count > 99 ? "99+" : item.count}
                            </span>
                          )}
                        </span>
                        <span className={`hidden overflow-hidden whitespace-nowrap font-bold ${!isChat ? "xl:inline" : ""} `}>{item.name}</span>
                      </div>
                    )}
                  </NavLink>
                </li>
              ))}
            </ul>
            <button onClick={onOpenPopup} className={`flex justify-center items-center fab p-3 ${!isChat ? "xl:w-full xl:py-2" : ""}  font-bold mt-1 xl:overflow-hidden xl:whitespace-nowrap`}>
              <NotePencil size={30} className={`${!isChat ? "xl:me-1" : ""}`} />
              <span className={`hidden ${!isChat ? "xl:inline-block" : ""}`}>{t("Post")}</span>
            </button>
          </div>
          <button type="button" popoverTarget="logout-menu" aria-label={t("Profile")} className="flex gap-2 shrink-0 pill p-2 justify-center items-center my-2 cursor-pointer">
            <Avatar src={data?.profile?.avatar_url} />
            <div className={`hidden text-start ${!isChat ? "xl:block" : ""} min-w-0 flex-1`}>
              <span className="h5 truncate">{data?.profile?.display_name}</span>
            </div>
          </button>
          <div id="logout-menu" popover="auto" className="logout-menu card p-0 shadow-lg">
            <div className="p-4 border-b border-inherit"><LegalLinks newTab /></div>
            <button
              type="button"
              popoverTarget="logout-menu"
              popoverTargetAction="hide"
              onClick={() => logout()}
              className="flex w-full items-center justify-center gap-3 p-3 font-bold whitespace-nowrap cursor-pointer text-ink-black dark:text-ink-white"
            >
              <SignOut size={25} />
              {t("Logout")}
            </button>
          </div>
        </nav>
      </div>
    </>
  );
}

export default SideNavbar;
