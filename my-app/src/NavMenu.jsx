function NavMenu({ items, onSetId, id }) {
    const style = "border-b-3 border-primary rounded-full"
    return (
        <nav>
            <ul className="flex">
                {items && items.map((item, index) => (
                    <li onClick={() => onSetId(index)} key={index} className="flex justify-center flex-1 pill p-0 rounded-none">
                        <button type="button" onClick={() => onSetId(index)} className="w-full">
                            <div className="flex flex-col">
                                <span className={`py-4 text-sm font-bold ${index !== id ? "text-ink-gray dark:text-ink-slate" : ""}`}>{item}</span>
                                <span className={index === id ? style : ""}></span>
                            </div>
                        </button>
                    </li>
                ))}
            </ul>
        </nav>
    );
}

export default NavMenu;