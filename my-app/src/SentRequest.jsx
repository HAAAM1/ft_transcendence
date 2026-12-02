import Avatar from "./Avatar";

function SentRequest() {
    return (
        <section className="p-4 border-inherit">
            <h3 className="h3">Sent requests</h3>
            <ul className="flex flex-col border-inherit py-4">
                {Array.from({ length: 25 }, (_, index) => (
                    <li key={index} className="flex gap-3 sm:items-center p-3 rounded-xl border border-inherit mb-2">
                        <div className="flex gap-3 min-w-0 flex-1">
                            <Avatar size={48} />
                            <div className="flex flex-col justify-center min-w-0">
                                <h4 className="h4 truncate">John Doe</h4>
                                <h6 className="h6 text-ink-gray dark:text-ink-slate">Status</h6>
                            </div>
                        </div>
                        <div className="flex items-center border-inherit">
                            <button className="pill text-sm font-bold border border-inherit">Cancel</button>
                        </div>
                    </li>
                ))}
            </ul>
        </section>
    );
}

export default SentRequest;