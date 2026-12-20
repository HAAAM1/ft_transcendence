import { useEffect, useEffectEvent, useState } from "react";
import { PauseIcon, PlayIcon } from "@phosphor-icons/react";
import { useTranslation } from "react-i18next";
import { VoiceVisualizer, useVoiceVisualizer } from "react-voice-visualizer";
import { formatVoiceTime } from "./formatVoiceTime";

export default function VoicePlayer({ clip }: { clip: Blob }) {
    const { t } = useTranslation("message_input");
    const [playbackError, setPlaybackError] = useState(false);
    const controls = useVoiceVisualizer({ onErrorPlayingAudio: () => setPlaybackError(true) });
    const { audioRef, audioSrc, duration, currentAudioTime: position, isAvailableRecordedAudio } = controls;
    const playing = !controls.isPausedRecordedAudio;
    const failed = playbackError || !!controls.error;
    const load = useEffectEvent(() => controls.setPreloadedAudioBlob(clip));
    const time = formatVoiceTime(position);
    const total = formatVoiceTime(duration);

    function seek(seconds: number) {
        if (audioRef.current) audioRef.current.currentTime = seconds;
        controls.setCurrentAudioTime(seconds);
    }

    useEffect(() => {
        load();
    }, [clip]);

    useEffect(() => () => {
        if (audioSrc) URL.revokeObjectURL(audioSrc);
    }, [audioSrc]);

    const Icon = playing ? PauseIcon : PlayIcon;
    return (
        <div role="group" aria-label={t("voice")} className="card border-none bg-primary text-ink-white flex items-center gap-3 p-3">
            <button type="button" aria-label={t(playing ? "pause" : "play")}
                disabled={!isAvailableRecordedAudio || failed}
                className="grid size-10 shrink-0 place-items-center rounded-full bg-ink-white text-primary-text cursor-pointer hover:brightness-95 disabled:opacity-60 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ink-white"
                onClick={controls.togglePauseResume}>
                <Icon size={20} weight="fill" />
            </button>
            <div dir="ltr" className={failed ? "hidden" : "relative min-w-0 flex-1 rounded-sm has-focus-visible:outline-2 has-focus-visible:outline-ink-white"}>
                <VoiceVisualizer controls={controls} height={32} barWidth={3} gap={2}
                    mainBarColor="#fff" secondaryBarColor="rgba(255,255,255,0.5)"
                    isDefaultUIShown={false} isControlPanelShown={false}
                    isProgressIndicatorShown={false} isAudioProcessingTextShown={false} />
                <input type="range" min={0} max={duration} step="any" value={position}
                    disabled={!isAvailableRecordedAudio} aria-label={t("seek")}
                    aria-valuetext={`${time} / ${total}`}
                    onChange={event => seek(event.target.valueAsNumber)}
                    className="absolute inset-0 z-10 size-full cursor-pointer opacity-0" />
            </div>
            {failed ? <span role="alert" className="text-sm">{t("playbackError")}</span> :
                <span dir="ltr" className="text-xs font-semibold tabular-nums">
                    {playing || position ? time : total}
                </span>}
        </div>
    );
}
