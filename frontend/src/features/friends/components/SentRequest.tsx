import { useTranslation } from "react-i18next";
import Avatar from "../../../components/ui/Avatar";

function SentRequest() {
    const {t} = useTranslation("sent_request")
    return (
        <section className="p-4 border-inherit">
            <h3 className="h3">{t("title")}</h3>
            <ul className="flex flex-col gap-2 border-inherit py-4">
                {Array.from({ length: 25 }, (_, index) => (
                    <li key={index} className="flex gap-3 sm:items-center p-3 rounded-xl border border-inherit">
                        <div className="flex gap-3 min-w-0 flex-1">
                            <Avatar size={48} />
                            <div className="flex flex-col justify-center min-w-0">
                                <h4 className="h4 truncate">John Doe</h4>
                            </div>
                        </div>
                        <div className="flex items-center border-inherit">
                            <button className="pill text-sm font-bold border border-inherit">{t("cancel")}</button>
                        </div>
                    </li>
                ))}
            </ul>
        </section>
    );
}

export default SentRequest;