import Avatar from "./Avatar";
import { useTranslation } from "react-i18next";
// TODO(migration): Phosphor's unsuffixed exports are deprecated; aliases preserve existing names.
import { XIcon as X, CheckIcon as Check } from "@phosphor-icons/react";


function FriendRequest() {
    const {t} = useTranslation('friend_request')
    return (
        <section className="p-4 border-inherit">
            <h3 className="h3">{t("title")}</h3>
            <ul className="flex flex-col gap-2 border-inherit py-4">
                {Array.from({ length: 25 }, (_, index) => (
                    <li key={index} className="flex gap-3 sm:items-center p-3 rounded-xl border border-inherit">
                        <div className="flex min-w-0 flex-1">
                            <Avatar size={48} />
                            <div className="flex flex-col justify-center ms-3 min-w-0">
                                <h4 className="h4 truncate">John Doe</h4>
                                <span className="h6 text-ink-gray dark:text-ink-slate">Status</span>
                            </div>
                        </div>
                        <div className="flex items-center border-inherit text-sm font-bold gap-2">
                            <button title="Decline" className="pill border border-inherit p-2">
                                <X weight="bold" size={20} />
                            </button>
                            <button title="Accept" className="btn p-2">
                                <Check weight="bold" size={20} />
                            </button>
                        </div>
                    </li>
                ))}
            </ul>
        </section>
    );
}

export default FriendRequest;
