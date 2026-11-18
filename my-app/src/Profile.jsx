import Post from "./Post";
import TopHeader from "./TopHeader";
import defaultProfile from '../assets/default_profile.png'
import SearchBar from "./SearchBar";



function Profile({ user }) {
    const divStyle = user && user.bgURL ? `bg-[url(${user.bgURL})]` : "bg-rule-light dark:bg-rule-dim"
    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 border-x border-rule-light dark:border-rule-dim overflow-hidden">
                <TopHeader user={{ name: "Name", posts: 0 }} />
                <div className="h-32 sm:h-48">
                    <div className={`${divStyle} h-full`}></div>
                </div>
                <div className="flex justify-between">
                    <div className="w-1/4 ms-3 -translate-y-1/2 rounded-full border-4 border-ink-white dark:border-dark-bg">
                        <img src={defaultProfile} className="rounded-full hover:brightness-90 transition-[filter] ease-in-out" alt="profile image" />
                    </div>
                    <button className="btn-outline h-fit me-3 mt-3">Edit profile</button>
                    {/* <button className="btn h-fit me-5 mt-3 py-2">Follow</button> */}
                </div>
                <div className="p-4 -mt-15 ">
                    <div className="mb-2">
                        <p className="font-bold text-xl">Name</p>
                    </div>
                    <p className="">
                        Lorem, ipsum dolor sit amet consectetur adipisicing elit.
                        Corporis magni nisi facere. Expedita fugit inventore sunt ducimus tenetur,
                        ipsum porro accusamus quo ea saepe consectetur reprehenderit voluptatem repudiandae impedit molestiae!
                    </p>
                    <div className="mt-4">
                        <a className="font-bold" href="#">0 <span className="font-normal text-ink-gray dark:text-ink-slate">Following</span></a>
                        <a className="ms-5 font-bold" href="#">0 <span className="font-normal text-ink-gray dark:text-ink-slate">Followers</span></a>
                    </div>
                </div>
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