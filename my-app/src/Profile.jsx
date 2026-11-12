import Avatar from "./Avatar";
import TopHeader from "./TopHeader";

function Profile() {
    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 border-x border-rule-light dark:border-rule-dim">
                <TopHeader user={{ name: "Name", posts: 0 }} />
            </div>
            <div className="lg:min-w-88 hidden min-[940px]:block"></div>
        </>
    );
}

export default Profile;