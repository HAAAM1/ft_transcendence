import { Form } from "react-router";
import { useTranslation } from "react-i18next";
import { MagnifyingGlassIcon as MagnifyingGlass } from "@phosphor-icons/react";
import { useState } from "react";

function SearchBar({ initialSearch = "", profiles = false }: { initialSearch?: string; profiles?: boolean }) {
    const { t } = useTranslation(["search", "translation"]);
    const placeholder = t(profiles ? "profiles_placeholder" : "search_placeholder");
    const [search, setSearch] = useState(initialSearch);
    const invalid = search.includes("\0");
    const [showSuggestion, setShowSuggestion] = useState(false);

    return (
        <Form action="/explore" role="search" className="w-full min-w-0 my-2"
            onSubmit={event => {
                if (invalid || (!search.trim() && !initialSearch)) event.preventDefault();
                setShowSuggestion(false);
            }}
            onKeyDown={event => {
                if (event.key === "Escape") setShowSuggestion(false);
            }}>
            {profiles && <input type="hidden" name="tab" value="profiles" />}
            <label className="p-2 border border-rule-light dark:border-rule-dim rounded-full flex items-center focus-within:ring-2 focus-within:ring-primary focus-within:border-primary">
                <MagnifyingGlass size={20} weight="bold" className="shrink-0 text-ink-gray dark:text-ink-slate me-2" />
                <input type="search" name="search" aria-invalid={invalid} value={search}
                    onChange={event => { setSearch(event.target.value); setShowSuggestion(true); }}
                    onFocus={() => setShowSuggestion(true)}
                    aria-label={placeholder} placeholder={placeholder}
                    className="w-full min-w-0 focus:outline-none placeholder-ink-gray dark:placeholder-ink-slate" />
            </label>
            {invalid && <p className="err-msg" role="alert">{t("translation:null_character")}</p>}
            {!invalid && showSuggestion && search.trim() && (
                <button type="submit" className="mt-2 flex w-full items-center gap-2 rounded-xl p-3 text-start cursor-pointer hover:bg-pill-hover dark:hover:bg-pill-hover-dark">
                    <MagnifyingGlass size={20} weight="bold" className="shrink-0" />
                    <span className="truncate">{t("search_for", { query: search.trim() })}</span>
                </button>
            )}
        </Form>
    );
}

export default SearchBar;
