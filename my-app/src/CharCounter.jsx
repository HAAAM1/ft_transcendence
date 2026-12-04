function CharCounter({ len, max_chars }) {
    return (
        <div className="text-end mt-2 text-sm">
            <span>{len}</span>
            <span> / {max_chars}</span>
        </div>
    );
}

export default CharCounter;