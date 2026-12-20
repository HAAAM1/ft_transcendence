import { useVoiceRecorder } from "../../../hooks/useVoiceRecorder";
import { ArrowUpIcon, StopIcon, TrashIcon } from "@phosphor-icons/react";
import { useTranslation } from "react-i18next";
import VoicePlayer from "./VoicePlayer";
import LiveWaveform from "./LiveWaveform";

type Props = { onCancel: () => void; onAdd: (clip: Blob) => void };

export default function VoiceRecorder({ onCancel, onAdd }: Props) {
    const { t } = useTranslation("message_input");
    const { recorder, clip, time, failed } = useVoiceRecorder();

    return (
        <div className="rounded-3xl border border-rule-light dark:border-rule-dim p-3">
            <div className="flex items-center gap-2">
                <button type="button" className="pill p-2" aria-label={t("discard")} onClick={onCancel}>
                    <TrashIcon size={20} />
                </button>
                {failed && <span role="alert">{t("error")}</span>}
                {!failed && !recorder && !clip && <span role="status">{t("waiting")}</span>}
                {!failed && recorder && <>
                    <div className="min-w-0 flex-1" dir="ltr">
                        <LiveWaveform stream={recorder.stream} />
                    </div>
                    <span className="tabular-nums" dir="ltr">{time}</span>
                    <button type="button" className="btn rounded-full p-2" aria-label={t("stop")} onClick={() => recorder.stop()}>
                        <StopIcon size={18} weight="fill" />
                    </button>
                </>}
                {clip && <>
                    <div className="min-w-0 flex-1">
                        <VoicePlayer clip={clip} />
                    </div>
                    <button type="button" className="btn rounded-full p-2" aria-label={t("send")} onClick={() => onAdd(clip)}>
                        <ArrowUpIcon size={18} weight="bold" />
                    </button>
                </>}
            </div>
        </div>
    );
}
