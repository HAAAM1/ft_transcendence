import Avatar from "./Avatar";
import TopHeader from "./TopHeader";

function Chat() {
    return (
        <div className="flex">
            <div tabIndex={0} className="min-h-screen w-md border-x border-rule-light dark:border-rule-dim">
                <TopHeader />
                <ul className="p-4">
                    <li className="flex overflow-hidden">
                        <Avatar size={48} />
                        <div className="w-full ms-4 min-w-0">
                            <div className="flex justify-between">
                                <span className="truncate max-w-9/10">Name</span>
                                <span className="text-ink-gray dark:text-ink-slate">now</span>
                            </div>
                            <p className="text-ink-gray dark:text-ink-slate truncate max-w-9/10">sender: last message</p>
                        </div>
                    </li>
                </ul>
            </div>
            <div className="w-2xl">
                
            </div>
        </div>
    );
}

export default Chat;