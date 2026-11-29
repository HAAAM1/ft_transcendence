import SearchBar from "./SearchBar";
import TopHeader from "./TopHeader";

function Settings() {
    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 border-x border-rule-light dark:border-rule-dim">
                <TopHeader />
              
            </div>
            <SearchBar />
        </>
    );
}

export default Settings;