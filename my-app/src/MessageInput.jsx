import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faArrowUp } from '@fortawesome/free-solid-svg-icons';

function MessageInput() {
    return (
        <div className="sticky bottom-0 w-full p-4 bg-light-bg dark:bg-dark-bg">
            <div className="w-full flex items-center px-4 py-2 border border-rule-light dark:border-rule-dim rounded-3xl">
                <textarea type="text" placeholder="Message" className="field-sizing-content resize-none max-h-60 w-full focus:outline-none
                placeholder-ink-gray dark:placeholder-ink-slate" name="Message" id="Message" ></textarea>
                <FontAwesomeIcon icon={faArrowUp} size="sm" className="bg-primary text-ink-white self-end p-2 ms-2 rounded-full" />
            </div>
        </div>
    );
}

export default MessageInput;