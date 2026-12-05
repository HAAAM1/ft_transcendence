interface CharCounterProps {
    len: number;
    max_chars: number;
}

function CharCounter({ len, max_chars }: CharCounterProps) {
    return (
        <div className="text-end mt-2 text-sm">
            <span>{len}</span>
            <span> / {max_chars}</span>
        </div>
    );
}

export default CharCounter;
