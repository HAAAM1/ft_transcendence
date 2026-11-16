function MessageInput() {
    return (
        <div className="sticky bottom-0 p-4 bg-light-bg dark:bg-dark-bg">
            <div className="w-full px-4 py-2 border border-rule-light dark:border-rule-dim rounded-3xl">
                <textarea type="text" placeholder="Message" className="field-sizing-content resize-none w-full focus:outline-none
                placeholder-ink-gray dark:placeholder-ink-slate" name="Message" id="Message" ></textarea>
            </div>
        </div>
    );
}

export default MessageInput;