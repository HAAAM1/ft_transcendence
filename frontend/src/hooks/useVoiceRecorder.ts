import { useEffect, useState } from "react";
import { formatVoiceTime } from "../features/chat/components/formatVoiceTime";

const MAX_SECONDS = 300;

export function useVoiceRecorder() {
    const [recorder, setRecorder] = useState<MediaRecorder | null>(null);
    const [seconds, setSeconds] = useState(0);
    const [failed, setFailed] = useState(false);
    const [clip, setClip] = useState<Blob | null>(null);

    useEffect(() => {
        let cancelled = false;
        let stream: MediaStream | undefined;

        function closeMic() {
            stream?.getTracks().forEach(track => track.stop());
        }

        async function start() {
            stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            if (cancelled)
                return closeMic();

            const mic = new MediaRecorder(stream);
            mic.ondataavailable = ({ data }) => {
                if (cancelled)
                    return;
                closeMic();
                setRecorder(null);
                if (data.size)
                    setClip(data);
                else
                    setFailed(true);
            };
            mic.start();
            setRecorder(mic);
        }

        start().catch(() => {
            closeMic();
            if (!cancelled)
                setFailed(true);
        })

        return () => {
            cancelled = true;
            closeMic();
        };
    }, []);

    useEffect(() => {
        if (!recorder || failed)
            return;
        const started = performance.now();
        const timer = setInterval(() => {
            const elapsed = Math.floor((performance.now() - started) / 1000);
            setSeconds(elapsed);
            if (elapsed >= MAX_SECONDS && recorder.state === "recording")
                recorder.stop();
        }, 1000);
        return () => clearInterval(timer);
    }, [recorder, failed]);

    const time = formatVoiceTime(seconds);
    return { recorder, clip, time, failed };
}
