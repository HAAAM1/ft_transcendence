import Avatar from "./Avatar";
import TopHeader from "./TopHeader";

function Profile({ user }) {
    const divStyle = user && user.bgURL ? `bg-[url(${user.bgURL})]` : "bg-rule-light dark:bg-rule-dim"
    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 border-x border-rule-light dark:border-rule-dim">
                <TopHeader user={{ name: "Name", posts: 0 }} />
                <div className="h-1/6 sm:h-1/5">
                    <div className={`${divStyle} h-full`}></div>
                    <div className="w-1/4 translate-x-5 -translate-y-1/2">
                        <Avatar size={30} />
                    </div>
                </div>
            </div>
            <div className="lg:min-w-88 hidden min-[940px]:block"></div>
        </>
    );
}

export default Profile;