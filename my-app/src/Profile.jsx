import Post from "./Post";
import TopHeader from "./TopHeader";
import defaultProfile from '../assets/default_profile.png'
import SearchBar from "./SearchBar";
import NavMenu from "./NavMenu";
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faUserPlus, faLocationDot, faUserXmark } from '@fortawesome/free-solid-svg-icons';
import { faComment } from "@fortawesome/free-regular-svg-icons";



function Profile({ user }) {
    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 border-x border-rule-light dark:border-rule-dim overflow-hidden">
                <TopHeader user={{ name: "Name", posts: 0 }} />
                <div className="p-2 flex flex-col justify-between sm:items-center text-sm border-inherit sm:flex-row flex-wrap" >
                    <div className="flex items-center mb-4">
                        <div className="w-25 ms-1 rounded-full shrink-0">
                            <img src={defaultProfile} className="rounded-full hover:brightness-90 transition-[filter] ease-in-out" alt="profile image" />
                        </div>
                        <div className="flex flex-col ms-4">
                            <span className="font-bold text-2xl mb-1">John Doe</span>
                            <span className="font-bold text-xs text-ink-gray dark:text-ink-slate">
                                <FontAwesomeIcon icon={faLocationDot} className="me-1" />
                                Location
                            </span>
                            {/* <span className="text-2xs px-2 py-1 rounded-full bg-light-green-bg text-light-green dark:bg-dim-green-bg dark:text-dim-green font-bold">Online</span> */}
                        </div>
                    </div>

                    <div className="flex w-full  justify-end border-inherit  self-end">
                        <button className="flex-1 sm:flex-none pill border border-inherit me-2">
                            <FontAwesomeIcon icon={faComment} size="lg" />
                            <span className="ms-1 font-bold">Message</span>
                        </button>
                        {/* <button className="flex-1 sm:flex-none btn me-1 py-2">
                            <FontAwesomeIcon icon={faUserPlus} className="me-1" />
                            <span>Add friend</span>
                        </button> */}
                        {/* <button className="flex-1 sm:flex-none btn-outline outline-rule-light dark:outline-rule-dim text-ink-gray dark:text-ink-slate \
                        bg-inherit outline-2 me-1">Requested</button> */}
                         <button className="flex-1 sm:flex-none btn bg-ink-red me-1 py-2">
                            <FontAwesomeIcon icon={faUserXmark} className="me-1" />
                            <span>Remove Friend</span>
                        </button>
                        {/* <button className="flex-1 sm:flex-none btn-outline me-1">Edit profile</button> */}
                    </div>
                </div>
                <div className="p-4">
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