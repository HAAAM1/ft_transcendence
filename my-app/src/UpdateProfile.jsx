import Avatar from "./Avatar";
import TopHeader from "./TopHeader";
import { Link } from 'react-router-dom';
import { faAngleRight } from '@fortawesome/free-solid-svg-icons';
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';

function UpdateProfile() {

    return (
        <>
            <TopHeader title={"Update profile"} />
            <section tabIndex={0} className="w-full sm:w-150 border-rule-light dark:border-rule-dim">
                <Link to={"avatar"} className="flex justify-between items-center p-5 pill rounded-none border-b border-inherit overflow-hidden">
                    <div className="flex w-[90%]">
                        <Avatar size={48} />
                        <div className="flex flex-col justify-center ms-3 min-w-0">
                            <span className="text-bold">Edit Avatar</span>
                        </div>
                    </div>
                    <FontAwesomeIcon icon={faAngleRight} size="xs" className="rtl:rotate-180" />
                </Link>
            </section>
        </>

    );
}

export default UpdateProfile;