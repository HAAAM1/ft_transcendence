import { faBell } from "@fortawesome/free-solid-svg-icons";
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import defaultProfile from '../assets/default_profile.png'
import TopHeader from "./TopHeader";

function Notification() {
    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 border-x border-rule-light dark:border-rule-dim">
                <TopHeader />
                <a href="#" className="flex  py-2 px-5 bg-card-dim">
                    <FontAwesomeIcon icon={faBell} size="xl" className="text-primary pe-2" />
                    <div className="flex flex-col items-start">
                        <div className="flex justify-center pb-2">
                            <a className="rounded-full h-10" tabIndex="-1" href="#">
                                <img src={defaultProfile} className="size-10 rounded-full" alt="profile image" />
                            </a>
                        </div>
                        <p>New post notifications for <a href="#">Account name</a> <span> . 1h</span></p>
                    </div>
                </a>
            </div>
            <div className="lg:min-w-88 hidden min-[940px]:block"></div>
        </>
    );
}

export default Notification;