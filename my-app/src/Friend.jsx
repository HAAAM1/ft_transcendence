import Avatar from "./Avatar";
import { faAngleRight } from '@fortawesome/free-solid-svg-icons';
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';

function Friend() {
    return (
        <section className="p-4 border-inherit">
            <h3 className="h3">All friends</h3>
            <ul className="grid sm:grid-cols-2 border-inherit gap-2 py-4">
                {Array.from({ length: 25 }, (_, index) => (
                    <li key={index} className="border-inherit">
                        <a href="#" className="flex justify-between items-center p-3 pill rounded-xl border border-inherit overflow-hidden">
                            <div className="flex w-[90%]">
                                <Avatar size={48} />
                                <div className="flex flex-col justify-center ms-3 min-w-0">
                                    <h4 className="h4 truncate">John Doe</h4>
                                    <h6 className="h6 text-ink-gray dark:text-ink-slate">Status</h6>
                                </div>
                            </div>
                            <FontAwesomeIcon icon={faAngleRight} size="xs" className="rtl:rotate-180" />
                        </a>
                    </li>
                ))}
            </ul>
        </section>
    );
}

export default Friend;