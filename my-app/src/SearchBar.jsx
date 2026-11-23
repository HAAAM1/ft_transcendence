import { FontAwesomeIcon } from "@fortawesome/react-fontawesome"
import { faMagnifyingGlass } from "@fortawesome/free-solid-svg-icons"
import { useLocation } from 'react-router-dom';


function SearchBar({ hidden=true }) {
    const { pathname } = useLocation();
    const divStyle = pathname === "/explore" || pathname.startsWith("/chat") || !hidden ? "w-full my-2" : "lg:min-w-70 hidden min-[940px]:block mx-3";

    return (
        <div className={`${divStyle}`}>
            <div className="sticky top-2">
                <div className="p-2 border border-rule-light dark:border-rule-dim rounded-full \
                                flex items-center focus-within:ring-2 focus-within:ring-primary focus-within:border-primary">
                    <FontAwesomeIcon icon={faMagnifyingGlass} className="text-ink-gray dark:text-ink-slate me-2" />
                    <input type="text" placeholder="Search" className="w-full focus:outline-none \
                placeholder-ink-gray dark:placeholder-ink-slate" name="search" id="search" />
                </div>
            </div>
        </div>

    );
}

export default SearchBar;