import SearchBar from "./SearchBar";
import TopHeader from "./TopHeader";

function Friends() {
    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 border-x border-rule-light dark:border-rule-dim overflow-hidden">
                <TopHeader menuItems={["Friends", "Requests", "Sent"]} />
            </div>
            <SearchBar />
        </>
    );
}

export default Friends;