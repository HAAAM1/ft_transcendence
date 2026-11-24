import Avatar from "./Avatar";
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faUserXmark, faUserCheck } from '@fortawesome/free-solid-svg-icons';

function FriendRequest() {
    return (
        <div className="p-4 border-inherit">
            <h3 className="h3">Friend requests</h3>
            <div className="grid border-inherit py-4">
                {Array.from({ length: 25 }, (_, index) => (
                    <div className="flex flex-col justify-between sm:items-center p-3 rounded-xl border border-inherit mb-2 overflow-hidden sm:flex-row">
                        <div className="flex sm:max-w-3/6 mb-5 sm:mb-0">
                            <Avatar size={48} />
                            <div className="flex flex-col justify-center ms-3 min-w-0">
                                <span className="text-bold truncate">John Doe</span>
                                <span className="text-sm text-ink-gray dark:text-ink-slate">status</span>
                            </div>
                        </div>
                        <div className="flex w-full sm:w-fit items-center border-inherit">
                            <button className="pill flex-1 sm:flex-none shrink-0 py-1  border border-inherit me-2">
                                <FontAwesomeIcon icon={faUserXmark} size="sm" className="me-1" />
                                <span className="text-sm font-bold">Decline</span>
                            </button>
                            <button className="btn flex-1 sm:flex-none shrink-0 py-1">
                                <FontAwesomeIcon icon={faUserCheck} size="sm" className="me-1" />
                                <span className="text-sm">Accept</span>
                            </button>
                            {/* <button className="pill text-sm font-bold border border-inherit">Cancel</button> */}
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
}

export default FriendRequest;