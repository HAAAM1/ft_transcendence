import Avatar from "./Avatar";

function SentRequests() {
    return (
        <div className="p-4 border-inherit">
            <h3 className="h3">Sent requests</h3>
            <div className="grid border-inherit py-4">
                {Array.from({ length: 25 }, (_, index) => (
                    <div key={index} className="flex justify-between sm:items-center p-3 rounded-xl border border-inherit mb-2 overflow-hidden flex-wrap">
                        <div className="flex max-w-4/6">
                            <Avatar size={48} />
                            <div className="flex flex-col justify-center ms-3 min-w-0">
                                <span className="text-bold truncate">John Doe</span>
                                <span className="text-sm text-ink-gray dark:text-ink-slate">status</span>
                            </div>
                        </div>
                        <div className="flex items-center border-inherit">
                            <button className="pill text-sm font-bold border border-inherit">Cancel</button>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
}

export default SentRequests;