import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faArrowUp } from '@fortawesome/free-solid-svg-icons';
import { useTranslation } from 'react-i18next';

function MessageInput() {
    const {t} = useTranslation("message_input")
    return (
        <footer className="sticky bottom-0 w-full p-4 bg-light-bg dark:bg-dark-bg">
            <form className="w-full flex px-4 py-2 border border-rule-light dark:border-rule-dim rounded-3xl">
                <textarea type="text" placeholder={t("placeholder")} className="self-center field-sizing-content resize-none max-h-60 w-full focus:outline-none
                placeholder-ink-gray dark:placeholder-ink-slate" name="Message" id="Message" ></textarea>
                 <button type="submit" className="btn rounded-full ms-2 px-2 py-1 self-end">
                    <FontAwesomeIcon icon={faArrowUp} size="sm" />
                </button>
            </form>
        </footer>
    );
}

export default MessageInput;