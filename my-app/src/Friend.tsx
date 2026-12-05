import Avatar from "./Avatar";
import { useTranslation } from "react-i18next";
// TODO(migration): The unsuffixed Phosphor export is deprecated; the Icon export is equivalent.
import { CaretRightIcon as CaretRight } from "@phosphor-icons/react";

function Friend() {
    const {t} = useTranslation('friend')
    return (
        <section className="p-4 border-inherit">
            <h3 className="h3">{t('title')}</h3>
            <ul className="grid sm:grid-cols-2 border-inherit gap-2 py-4">
                {Array.from({ length: 25 }, (_, index) => (
                    <li key={index} className="border-inherit min-w-0">
                        <a href="#" className="flex items-center gap-3 p-3 pill rounded-xl border border-inherit">
                            <Avatar size={48} />
                            <div className="flex flex-col min-w-0 flex-1">
                                <h4 className="h4 truncate">John Doe</h4>
                                <span className="h6 text-ink-gray dark:text-ink-slate">Status</span>
                            </div>
                            <CaretRight aria-hidden="true" weight="bold" size={12} className="rtl:rotate-180" />
                        </a>
                    </li>
                ))}
            </ul>
        </section>
    );
}

export default Friend;
