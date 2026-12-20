export function formatVoiceTime(seconds: number) {
    const wholeSeconds = Math.floor(seconds);
    return Math.floor(wholeSeconds / 60) + ":" + String(wholeSeconds % 60).padStart(2, "0");
}
