import TopHeader from "./TopHeader";

function Notification() {
    return (
        <>
            <div tabIndex={0} className="w-full sm:max-w-150 border-x border-rule-light dark:border-rule-dim p-2">
                <TopHeader />
                <div className="">
                    <p>New post notifications for <a href="#">Account name</a> <span> . 1h</span></p>
                </div>
            </div>
            <div className="lg:min-w-88 hidden min-[940px]:block"></div>
        </>
    );
}

export default Notification;