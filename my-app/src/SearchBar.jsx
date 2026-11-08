import { FontAwesomeIcon } from "@fortawesome/react-fontawesome"
import { faMagnifyingGlass } from "@fortawesome/free-solid-svg-icons"
import { useLocation } from 'react-router-dom';


function SearchBar() {
    const { pathname } = useLocation();
    const divStyle = pathname === "/explore" ? "" : "min-w-70 max-w-88 hidden min-[940px]:block";

    return (
        <div className={`w-full ${divStyle}`}>
            <div className="sticky top-2 m-2">
                <div className="p-2 border border-rule-light dark:border-rule-dim rounded-full \
                                flex items-center focus-within:ring-2 focus-within:ring-primary focus-within:border-primary">
                    <FontAwesomeIcon icon={faMagnifyingGlass} className="text-ink-gray dark:text-ink-slate mr-2" />
                    <input type="text" placeholder="Search" className="w-full focus:outline-none \
                placeholder-ink-gray dark:placeholder-ink-slate" name="search" id="search" />
                </div>
            </div>
        </div>

    );
}

export default SearchBar;