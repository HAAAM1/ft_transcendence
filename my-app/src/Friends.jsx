import Friend from "./Friend";
import SearchBar from "./SearchBar";
import TopHeader from "./TopHeader";
import FriendRequest from "./FriendRequest"

function Friends() {
    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 border-x border-rule-light dark:border-rule-dim">
                <TopHeader menuItems={["Friends", "Requests", "Sent"]} />
                <div className="p-4 border-inherit">
                    <h3 className="h3">All friends</h3>
                    <div className="grid sm:grid-cols-2 border-inherit gap-2 py-4">
                        {Array.from({ length: 25 }, (_, index) => (
                            <Friend key={index} />
                        ))}
                    </div>
                    {/* <FriendRequest /> */}
                </div>
            </div>
            <SearchBar />
        </>
    );
}

export default Friends;