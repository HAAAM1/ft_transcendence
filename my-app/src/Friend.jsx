import Avatar from "./Avatar";

function Friend() {
    return (
        <div className="flex items-center p-4 pill rounded-xl border border-inherit">
            <Avatar size={48} />
            <div className="flex flex-col justify-center ms-3">
                <span className="text-bold">John Doe</span>
                <span className="text-sm text-ink-gray dark:text-ink-slate">status</span>
            </div>
        </div>
    );
}

export default Friend;