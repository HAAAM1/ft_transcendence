import { useState, useRef, useEffect } from "react";
import { useParams } from "react-router";
import VoicePlayer from "./VoicePlayer";
import { useTranslation } from "react-i18next";
import ChatHeader from "./ChatHeader";
import Message from "./Message";
import MessageInput from "./MessageInput";

function Conversation() {
    const { id } = useParams();
    return <Thread key={id} />;
}

function Thread() {
    const { t } = useTranslation("message_input");
    const [clips, setClips] = useState<Blob[]>([]);
    const panel = useRef<HTMLElement>(null);
    useEffect(() => {
        if (clips.length && panel.current) panel.current.scrollTop = panel.current.scrollHeight;
    }, [clips]);
    return (
        <section ref={panel} className="flex flex-col overflow-y-auto h-full border-x border-rule-light dark:border-rule-dim max-w-full sm:w-150 2md:w-130 xl:w-200">
            <ChatHeader />
            <div className="p-4 flex flex-col flex-1">
                {Array.from({ length: 3 }, (_, index) => (
                    <Message key={index} />
                ))}
                {clips.map((clip, index) => (
                    <div key={index} className="self-end my-2 w-80 max-w-[85%] sm:max-w-[55%] min-w-0">
                        <VoicePlayer clip={clip} />
                    </div>
                ))}
            </div>
            <MessageInput onAdd={clip => setClips(previous => [...previous, clip])} />
        </section>
    );
}

export default Conversation;