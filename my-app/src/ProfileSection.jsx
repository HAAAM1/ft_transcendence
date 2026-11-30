import Avatar from "./Avatar";
import { faAngleRight } from '@fortawesome/free-solid-svg-icons';
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { Link } from 'react-router-dom';

function ProfileSection() {
    return (
        <li className="border-inherit">
            <Link to={"profile"} className="flex justify-between items-center p-5 pill rounded-none border-b border-inherit overflow-hidden">
                <div className="flex w-[90%]">
                    <Avatar size={48} />
                    <div className="flex flex-col justify-center ms-3 min-w-0">
                        <span className="text-bold">Update profile</span>
                        <span className="text-sm text-ink-gray dark:text-ink-slate truncate">John Doe</span>
                    </div>
                </div>
                <FontAwesomeIcon icon={faAngleRight} size="xs" className="rtl:rotate-180" />
            </Link>
        </li>
    );
}

export default ProfileSection;