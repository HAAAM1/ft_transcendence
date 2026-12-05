import { useTranslation } from 'react-i18next';
// TODO(migration): The unsuffixed Phosphor export is deprecated; the Icon export is equivalent.
import { ArrowUpIcon as ArrowUp } from "@phosphor-icons/react";

function MessageInput() {
    const {t} = useTranslation("message_input")
    return (
        <footer className="sticky bottom-0 w-full p-4 bg-light-bg dark:bg-dark-bg">
            <form className="w-full flex px-4 py-2 border border-rule-light dark:border-rule-dim rounded-3xl">
                {/* TODO(migration): Removed the invalid textarea type attribute;
                textareas are text controls by definition, so behavior is unchanged. */}
                <textarea placeholder={t("placeholder")} className="self-center field-sizing-content resize-none max-h-60 w-full focus:outline-none
                placeholder-ink-gray dark:placeholder-ink-slate" name="Message" id="Message"></textarea>
                 <button type="submit" className="btn rounded-full ms-2 p-2 self-end">
                    <ArrowUp weight="bold" />
                </button>
            </form>
        </footer>
    );
}

export default MessageInput;
