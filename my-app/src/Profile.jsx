import Post from "./Post";
import TopHeader from "./TopHeader";
import SearchBar from "./SearchBar";
import NavMenu from "./NavMenu";
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faUserPlus, faLocationDot, faUserXmark } from '@fortawesome/free-solid-svg-icons';
import { faComment } from "@fortawesome/free-regular-svg-icons";
import Avatar from "./Avatar";

function Profile({ user }) {
    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 border-x border-rule-light dark:border-rule-dim overflow-hidden">
                <TopHeader user={{ name: "NameNameNameNameNameNameNameNameNameNameNameNameNameNameNameNameNameNameName", posts: 0 }} />
                <div className="p-4 flex flex-col text-sm border-inherit" >
                    <div className="flex items-center mb-4 sm:mb-0">
                        <Avatar size={100} />
                        <div className="flex flex-col ms-4">
                            <span className="font-bold text-2xl mb-1">John Doe</span>
                            <span className="font-bold text-xs text-ink-gray dark:text-ink-slate">
                                <FontAwesomeIcon icon={faLocationDot} className="me-1" />
                                Location
                            </span>
                        </div>
                    </div>
                    <div className="flex justify-end w-full border-inherit">
                        <button className="flex-1 sm:flex-none pill border border-inherit me-2">
                            <FontAwesomeIcon icon={faComment} size="lg" />
                            <span className="ms-1 font-bold">Message</span>
                        </button>
                        {/* <button className="flex-1 sm:flex-none btn py-2">
                            <FontAwesomeIcon icon={faUserPlus} className="me-1" />
                            <span>Add friend</span>
                        </button> */}
                        {/* <button className="flex-1 sm:flex-none btn-outline border-inherit text-ink-gray dark:text-ink-slate \
                        bg-inherit">Requested</button> */}
                        {/* <button className="flex-1 sm:flex-none btn bg-ink-red me-1 py-2">
                            <FontAwesomeIcon icon={faUserXmark} className="me-1" />
                            <span>Remove Friend</span>
                        </button> */}
                        <button className="flex-1 sm:flex-none btn-outline">Edit profile</button>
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