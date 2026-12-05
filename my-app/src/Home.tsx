import TopHeader from "./TopHeader"
import Post from "./Post"
import SearchBar from "./SearchBar";
import { useTranslation } from "react-i18next";
import NavMenu from "./NavMenu";

function Home() {
    const {t} = useTranslation("home")
    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 max-w-full border-x border-rule-light dark:border-rule-dim">
                <NavMenu items={[t('for_you'), t('following')]} />
                <Post />
                <Post />
            </div>
            <SearchBar />
        </>

    );
}

export default Home;