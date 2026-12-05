import { useLocation } from 'react-router-dom';
import { useTranslation } from "react-i18next";
// TODO(migration): The unsuffixed Phosphor export is deprecated; the Icon export is equivalent.
import { MagnifyingGlassIcon as MagnifyingGlass } from "@phosphor-icons/react";

function SearchBar() {
    const { t } = useTranslation('search');
    const { pathname } = useLocation();
    const divStyle = pathname === "/explore" || pathname.startsWith("/chat") ? "w-full my-2" : "hidden 2md:block min-w-70 mx-3";

    return (
        <aside className={`${divStyle}`}>
            <div className="sticky top-2">
                <div className="p-2 border border-rule-light dark:border-rule-dim rounded-full \
                                flex items-center focus-within:ring-2 focus-within:ring-primary focus-within:border-primary">
                    <MagnifyingGlass aria-hidden="true" size={20} weight="bold" className="text-ink-gray dark:text-ink-slate me-2" />
                    <input type="text" placeholder={t('search_placeholder')} className="w-full focus:outline-none \
                placeholder-ink-gray dark:placeholder-ink-slate" name="search" id="search" />
                </div>
            </div>
        </aside>

    );
}

export default SearchBar;
