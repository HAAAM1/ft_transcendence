import Avatar from "./Avatar";
import { faAngleRight } from '@fortawesome/free-solid-svg-icons';
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';

function AllFriends() {
    return (
        <div className="p-4 border-inherit">
            <h3 className="h3">All friends</h3>
            <div className="grid sm:grid-cols-2 border-inherit gap-2 py-4">
                {Array.from({ length: 25 }, (_, index) => (
                    <a key={index} href="#" className="flex justify-between items-center p-3 pill rounded-xl border border-inherit overflow-hidden">
                        <div className="flex w-[90%]">
                            <Avatar size={48} />
                            <div className="flex flex-col justify-center ms-3 min-w-0">
                                <span className="text-bold truncate">John Doe</span>
                                <span className="text-sm text-ink-gray dark:text-ink-slate">status</span>
                            </div>
                        </div>
                        <FontAwesomeIcon icon={faAngleRight} size="xs" className="rtl:rotate-180" />
                    </a>
                ))}
            </div>
        </div>
    );
}

export default AllFriends;