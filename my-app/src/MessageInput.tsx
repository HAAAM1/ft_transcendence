import { useTranslation } from 'react-i18next';
import { ArrowUp } from "@phosphor-icons/react";

function MessageInput() {
    const {t} = useTranslation("message_input")
    return (
        <footer className="sticky bottom-0 w-full p-4 bg-light-bg dark:bg-dark-bg">
            <form className="w-full flex px-4 py-2 border border-rule-light dark:border-rule-dim rounded-3xl">
                {/* TODO(migration): textarea does not support a type prop, but the
                existing attribute is preserved to avoid changing rendered output. */}
                <textarea {...({ type: "text" } as unknown as React.TextareaHTMLAttributes<HTMLTextAreaElement>)} placeholder={t("placeholder")} className="self-center field-sizing-content resize-none max-h-60 w-full focus:outline-none
                placeholder-ink-gray dark:placeholder-ink-slate" name="Message" id="Message"></textarea>
                 <button type="submit" className="btn rounded-full ms-2 p-2 self-end">
                    <ArrowUp weight="bold" />
                </button>
            </form>
        </footer>
    );
}

export default MessageInput;
