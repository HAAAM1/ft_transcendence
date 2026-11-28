import Friend from "./AllFriends";
import SearchBar from "./SearchBar";
import TopHeader from "./TopHeader";
import FriendRequest from "./FriendRequests"
import SentRequests from "./SentRequests";
import { useState } from 'react';

function Friends() {
    const [id, setId] = useState(0);

    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 border-x border-rule-light dark:border-rule-dim">
                <TopHeader menuItems={["Friends", "Requests", "Sent"]} onSetId={setId} id={id} />
                {id === 0 ?
                    <Friend />
                    : id === 1 ?
                        <FriendRequest />
                        :
                        <SentRequests />
                }
            </div>
            <SearchBar />
        </>
    );
}

export default Friends;
// id 
// setId(newId)
// prevId saved
// prevId hidden
// newId visible