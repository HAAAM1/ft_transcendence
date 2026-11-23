import Avatar from "./Avatar";
import { faAngleRight } from '@fortawesome/free-solid-svg-icons';
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';

function Friend() {
    return (
        <div className="flex justify-between items-center p-3 pill rounded-xl border border-inherit overflow-hidden">
            <div className="flex w-6/7">
                <Avatar size={48} />
                <div className="flex flex-col justify-center ms-3 min-w-0">
                    <span className="text-bold truncate">John DoeJohn DoeJohn DoeJohn DoeJohn DoeDoeJohn DoeJohn DoeDoeJohn DoeJohn Doe</span>
                    <span className="text-sm text-ink-gray dark:text-ink-slate">status</span>
                </div>
            </div>
            <FontAwesomeIcon icon={faAngleRight} size="xs" className="rtl:rotate-180" />
        </div>
    );
}

export default Friend;