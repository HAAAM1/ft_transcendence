import Avatar from "./Avatar";
import Post from "./Post";
import TopHeader from "./TopHeader";
import { faLocationDot } from "@fortawesome/free-solid-svg-icons";
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';


function Profile({ user }) {
    const divStyle = user && user.bgURL ? `bg-[url(${user.bgURL})]` : "bg-rule-light dark:bg-rule-dim"
    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 border-x border-rule-light dark:border-rule-dim">
                <TopHeader user={{ name: "Name", posts: 0 }} />
                <div className="h-32 sm:h-48">
                    <div className={`${divStyle} h-full`}></div>
                </div>
                <div className="flex justify-between">
                    <div className="w-1/4 translate-x-5 -translate-y-1/2 rounded-full border-4 border-ink-white dark:border-dark-bg">
                        <Avatar size={30} />
                    </div>
                    <button className="btn-outline h-fit me-5 mt-3">Edit profile</button>
                    {/* <button className="btn h-fit me-5 mt-3">Follow</button> */}
                </div>
                <div className="p-4 -mt-15">
                    <div className="mb-2">
                        <p className="font-bold text-xl">Name</p>
                        <p className="text-sm text-ink-gray dark:text-ink-slate">@username</p>
                    </div>
                    <div>
                        Lorem ipsum dolor sit amet consectetur adipisicing elit. A cumque cum illo dicta nulla numquam optio,
                        aspernatur placeat earum? Quod magnam corrupti placeat praesentium temporibus architecto iure ea repellat eveniet!
                    </div>
                    <div className="my-2">
                        <FontAwesomeIcon icon={faLocationDot} className="text-ink-black dark:text-ink-white" />
                        <span className="ms-1">Location</span>
                    </div>
                    <div>
                        <a className="font-bold" href="#">0 <span className="font-normal text-ink-gray dark:text-ink-slate">Following</span></a>
                        <a className="ms-5 font-bold" href="#">0 <span className="font-normal text-ink-gray dark:text-ink-slate">Followers</span></a>
                    </div>
                </div>
                <div>
                    <Post />
                    <Post />
                </div>
            </div>
            <div className="lg:min-w-88 hidden min-[940px]:block"></div>
        </>
    );
}

export default Profile;