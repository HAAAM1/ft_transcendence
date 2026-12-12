interface CharCounterProps {
    len: number;
    max_chars: number;
    isSubtle?: boolean;
}

function CharCounter({ len, max_chars, isSubtle = true }: CharCounterProps) {
    return (
        <>
            {isSubtle ? (
                <div className="text-end mt-2 text-sm">
                    <span> {len}</span>
                    <span> / {max_chars}</span>
                </div>
            )
                :
                (
                    <div className="font-bold text-end">
                        <span className={`${len > max_chars ? "text-ink-red" : ""}`}>{len}</span>
                        <span> / {max_chars}</span>
                    </div>
                )
            }
        </>
    )
}

export default CharCounter;
