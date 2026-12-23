import LegalLinks from "./LegalLinks";
import { useMyProfilePath } from "../../hooks/profile";
import Avatar from "../ui/Avatar";
import { Link } from "react-router";
import { useTranslation } from 'react-i18next';
import { XIcon as X, UserIcon as User, BookmarkSimpleIcon as Bookmark, GearIcon as Gear, SignOutIcon as SignOut } from "@phosphor-icons/react";
import { useLogout } from "../../hooks/sessions";
import { useCurrentAccount } from "../../hooks/accounts";

function MobileSideBar({ onCloseSideBar, isSidebarOpen }) {
    const myProfilePath = useMyProfilePath();
    const { data } = useCurrentAccount();
    const { mutate: logout } = useLogout();
    const { t } = useTranslation("sidenavbar")
    const menuItems: { name: string; icon: typeof User; path: string }[] = [
        { name: t("Bookmarks"), icon: Bookmark, path: "/bookmarks" },
        { name: t("Profile"), icon: User, path: myProfilePath },
        { name: t("Settings"), icon: Gear, path: "/settings" },
        { name: t("Logout"), icon: SignOut, path: "/" },
    ];

    return (
        <div inert={!isSidebarOpen} className={`fixed top-0 inset-s-0 z-13 w-[70%] h-dvh overflow-y-auto bg-light-bg dark:bg-dark-bg ${isSidebarOpen ? "translate-x-0" : "-translate-x-full rtl:translate-x-full"} transition-transform duration-300 sm:hidden`}>
            <div className="p-5">
                <Avatar size={48} src={data?.profile?.avatar_url} />
                <h3 className="h2 mt-3">{data?.profile?.display_name}</h3>
                <div className="absolute top-3 inset-e-3 pill p-3" onClick={() => onCloseSideBar(false)}>
                    <X weight="bold" size={20} />
                </div>
            </div>
            <nav>
                <ul>
                    {menuItems.map((item, index) => (
                        <li key={index}>
                            {item.path !== "/" ?
                                <Link to={item.path} onClick={() => onCloseSideBar(false)} >
                                    <div className="flex gap-3 items-center px-5 py-3 pill rounded-none">
                                        <item.icon size={30} weight={"regular"} />
                                        <span className="font-bold">{item.name}</span>
                                    </div>
                                </Link>
                                :
                                <button className="flex w-full gap-3 items-center px-5 py-3 pill rounded-none" onClick={() => logout()}>
                                    <item.icon size={30} weight={"regular"} />
                                    <span className="font-bold">{item.name}</span>
                                </button>
                            }
                        </li>
                    ))}
                </ul>
            </nav>
            <div className="p-5"><LegalLinks newTab /></div>
        </div>
    );
}

export default MobileSideBar;
