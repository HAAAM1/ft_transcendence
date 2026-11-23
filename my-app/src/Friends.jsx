import Friend from "./Friend";
import SearchBar from "./SearchBar";
import TopHeader from "./TopHeader";

function Friends() {
    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 border-x border-rule-light dark:border-rule-dim overflow-hidden">
                <TopHeader menuItems={["Friends", "Requests", "Sent"]} />
                <div className="border-inherit">
                    <div className="p-4">
                        <SearchBar hidden={false} />
                    </div>
                    <div className="px-4 border-inherit">
                        <h3 className="h3">All friends</h3>
                        <div className="grid sm:grid-cols-2 border-inherit gap-2 py-4">
                            {Array.from({ length: 15 }, (_, index) => (
                                <Friend key={index} />
                            ))}
                        </div>
                    </div>
                </div>
            </div>
            <SearchBar />
        </>
    );
}

export default Friends;