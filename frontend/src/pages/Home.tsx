import Post from "../features/posts/components/Post"
import SearchBar from "../components/ui/SearchBar";
import { useTranslation } from "react-i18next";
import NavMenu from "../components/layout/NavMenu";
import Avatar from "../components/ui/Avatar";
import Logo from "../components/ui/Logo";
import { Link } from "react-router-dom";
import { GearIcon as Gear} from "@phosphor-icons/react";

function Home({ onOpenSideBar }) {
    const { t } = useTranslation("home")
    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 max-w-full border-x border-rule-light dark:border-rule-dim">
                <header className="sticky top-0 bg-light-bg dark:bg-dark-bg border-b border-inherit z-10">
                    <div className="flex p-3 pb-0 items-center justify-between sm:hidden">
                        <div className="flex cursor-pointer" onClick={() => onOpenSideBar(true)}>
                            <Avatar />
                        </div>
                        <Logo />
                        <Link to={"/settings"} className="pill p-1">
                            <Gear size={25} />
                        </Link>
                    </div>
                    <NavMenu items={[t('for_you'), t('following')]} />
                </header>
                <Post />
                <Post />
            </div>
            <SearchBar />
        </>
    );
}

export default Home;