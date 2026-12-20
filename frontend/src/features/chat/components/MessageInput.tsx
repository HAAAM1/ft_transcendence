import { useTranslation } from 'react-i18next';
import { ArrowUpIcon as ArrowUp, MicrophoneIcon } from "@phosphor-icons/react";

import { useState } from "react";
import VoiceRecorder from "./VoiceRecorder";

function MessageInput({ onAdd }: { onAdd: (clip: Blob) => void }) {
    const [recording, setRecording] = useState(false);
    const {t} = useTranslation("message_input")
    return (
        <footer className="sticky bottom-0 w-full p-4 bg-light-bg dark:bg-dark-bg">
            {recording && <VoiceRecorder onCancel={() => setRecording(false)} onAdd={clip => {
                onAdd(clip);
                setRecording(false);
            }} />}
            <form style={recording ? { display: "none" } : undefined} className="w-full flex px-4 py-2 border border-rule-light dark:border-rule-dim rounded-3xl">
                <textarea placeholder={t("placeholder")} className="self-center field-sizing-content resize-none max-h-60 w-full focus:outline-none
                placeholder-ink-gray dark:placeholder-ink-slate" name="Message" id="Message"></textarea>
                <button type="button" className="pill p-2 self-end" aria-label={t("record")} onClick={() => setRecording(true)}>
                    <MicrophoneIcon size={19} />
                </button>
                <button type="submit"  className="btn rounded-full ms-2 p-2 self-end">
                    <ArrowUp weight="bold" size={19} />
                </button>
            </form>
        </footer>
    );
}

export default MessageInput;
