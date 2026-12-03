import Avatar from "./Avatar";
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faUserXmark, faUserCheck } from '@fortawesome/free-solid-svg-icons';
import { useTranslation } from "react-i18next";

function FriendRequest() {
    const {t} = useTranslation('friend_request')
    return (
        <section className="p-4 border-inherit">
            <h3 className="h3">{t("title")}</h3>
            <ul className="flex flex-col gap-2 border-inherit py-4">
                {Array.from({ length: 25 }, (_, index) => (
                    <li key={index} className="flex flex-col gap-3 sm:items-center p-3 rounded-xl border border-inherit sm:flex-row">
                        <div className="flex min-w-0 flex-1">
                            <Avatar size={48} />
                            <div className="flex flex-col justify-center ms-3 min-w-0">
                                <h4 className="h4 truncate">John Doe</h4>
                                <span className="h6 text-ink-gray dark:text-ink-slate">Status</span>
                            </div>
                        </div>
                        <div className="flex w-full sm:w-fit items-center border-inherit text-sm font-bold gap-2">
                            <button className="pill flex-1 sm:flex-none border border-inherit">
                                <FontAwesomeIcon aria-hidden="true" icon={faUserXmark} className="me-1" />
                                {t("decline")}
                            </button>
                            <button className="btn flex-1 sm:flex-none py-2">
                                <FontAwesomeIcon aria-hidden="true" icon={faUserCheck} className="me-1" />
                                {t("accept")}
                            </button>
                        </div>
                    </li>
                ))}
            </ul>
        </section>
    );
}

export default FriendRequest;