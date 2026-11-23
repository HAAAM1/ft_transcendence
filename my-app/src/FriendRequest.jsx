import Avatar from "./Avatar";
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faUserXmark, faUserCheck } from '@fortawesome/free-solid-svg-icons';

function FriendRequest() {
    return (
        <div className="grid border-inherit py-4">
            {Array.from({ length: 25 }, (_, index) => (
                <div className="flex justify-between items-center p-3 rounded-xl border border-inherit mb-2 overflow-hidden">
                    <div className="flex max-w-3/5">
                        <Avatar size={48} />
                        <div className="flex flex-col justify-center ms-3 min-w-0">
                            <span className="text-bold truncate">John Doe</span>
                            <span className="text-sm text-ink-gray dark:text-ink-slate">status</span>
                        </div>
                    </div>
                    <div className="flex items-center border-inherit">
                        {/* <button className="pill p-2 border border-inherit me-2">
                            <FontAwesomeIcon icon={faUserXmark} />
                        </button>
                        <button className="btn shrink-0 py-2">
                            <FontAwesomeIcon icon={faUserCheck} className="me-1" />
                            <span className="text-sm">Accept</span>
                        </button> */}
                        <button className="pill text-sm font-bold border border-inherit">Cancel</button>
                    </div>
                </div>
            ))}
        </div>
    );
}

export default FriendRequest;