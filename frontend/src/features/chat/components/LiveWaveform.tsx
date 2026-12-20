import { useEffect, useState } from "react";
import { VoiceVisualizer, useVoiceVisualizer } from "react-voice-visualizer";

export default function LiveWaveform({ stream }: { stream: MediaStream }) {
    const controls = useVoiceVisualizer();
    const [audioData, setAudioData] = useState(new Uint8Array());

    useEffect(() => {
        const context = new AudioContext();
        const analyser = context.createAnalyser();
        context.createMediaStreamSource(stream).connect(analyser);

        const timer = window.setInterval(() => {
            const samples = new Uint8Array(analyser.frequencyBinCount);
            analyser.getByteTimeDomainData(samples);
            setAudioData(samples);
        }, 33);

        return () => {
            clearInterval(timer);
            void context.close();
        };
    }, [stream]);

    return (
        <VoiceVisualizer
            fullscreen
            controls={{ ...controls, audioData, isRecordingInProgress: true }}
            height={36} barWidth={2} gap={2} mainBarColor="#1D9BF0"
            isDefaultUIShown={false} isControlPanelShown={false}
        />
    );
}
