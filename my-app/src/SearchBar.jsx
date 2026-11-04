import { FontAwesomeIcon } from "@fortawesome/react-fontawesome"
import { faMagnifyingGlass } from "@fortawesome/free-solid-svg-icons"

function SearchBar() {
    return (
        <div className="fixed right-0 w-88 py-2 px-5 hidden lg:block">
            <div className="p-2 border border-rule-light dark:border-rule-dim rounded-full \
             flex items-center focus-within:ring-2 focus-within:ring-primary focus-within:border-primary">
                <FontAwesomeIcon icon={faMagnifyingGlass} className="text-ink-gray dark:text-ink-slate mr-1" />
                <input type="text" placeholder="Search" className="focus:outline-none \
                placeholder-ink-gray dark:placeholder-ink-slate" name="search" id="search" />
            </div>
        </div>
    );
}

export default SearchBar;