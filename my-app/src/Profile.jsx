import Post from "./Post";
import TopHeader from "./TopHeader";
import defaultProfile from '../assets/default_profile.png'
import SearchBar from "./SearchBar";
import NavMenu from "./NavMenu";
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faUserPlus } from '@fortawesome/free-solid-svg-icons';
import { faComment } from "@fortawesome/free-regular-svg-icons";



function Profile({ user }) {
    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 border-x border-rule-light dark:border-rule-dim overflow-hidden">
                <TopHeader user={{ name: "Name", posts: 0 }} />
                <div className="p-2 flex justify-between items-center text-sm border-inherit" >
                    <div className="w-1/5 ms-1 rounded-full border-4 border-ink-white dark:border-dark-bg">
                        <img src={defaultProfile} className="rounded-full hover:brightness-90 transition-[filter] ease-in-out" alt="profile image" />
                    </div>
                    <div className="flex border-inherit">
                        <div className="p-2 pill border border-inherit me-2">
                            <FontAwesomeIcon icon={faComment} size="lg" />
                        </div>
                        <button className="btn me-1 py-2">
                            <FontAwesomeIcon icon={faUserPlus} className="me-1" />
                            <span>Add friend</span>
                        </button>
                        {/* <button className="btn-outline outline-rule-light dark:outline-rule-dim text-ink-gray dark:text-ink-slate \
                        bg-inherit outline-2 me-3">Requested</button> */}
                        {/* <button className="btn-outline me-3">Edit profile</button> */}
                    </div>
                </div>
                <div className="p-4">
                    <div className="mb-2 flex items-center">
                        <span className="font-bold text-xl me-2">Name</span>
                        <span className="text-2xs px-2 py-1 rounded-full bg-light-green-bg text-light-green dark:bg-dim-green-bg dark:text-dim-green font-bold">Online</span>
                    </div>
                    <p>
                        Lorem ipsum dolor sit amet, consectetur adipisicing elit.
                        Consequatur enim expedita vitae recusandae velit illum molestiae debitis nostrum eius.
                        Similique mollitia quas repellendus, sequi blanditiis iure deserunt reiciendis dignissimos architecto?
                    </p>
                    <div className="mt-4">
                        <a className="font-bold" href="#">0 <span className="font-normal text-ink-gray dark:text-ink-slate">Friends</span></a>
                    </div>
                </div>
                <NavMenu items={["Posts", "Replies", "Likes"]} />
                <div>
                    <Post />
                    <Post />
                </div>
            </div>
            <SearchBar />
        </>

    );
}

export default Profile;