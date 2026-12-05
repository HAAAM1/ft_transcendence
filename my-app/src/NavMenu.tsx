interface NavMenuProps {
    items: string[];
    onSetId?: (id: number) => void;
    id?: number;
}

function NavMenu({ items, onSetId, id }: NavMenuProps) {
    const style = "block border-b-3 border-primary rounded-full transition-transform duration-300"

    return (
        <>
            {/* TODO(migration): Some existing callers omit onSetId; clicking
            their menu throws at runtime. Preserved intentionally. */}
            <div className="flex">
                {items && items.map((item, index) => (
                    <button type="button" key={index} onClick={() => onSetId!(index)} className="pill p-0 flex-1 rounded-none">
                        <div className="flex flex-col">
                            <span className={`py-4 text-sm font-bold ${index !== id ? "text-ink-gray dark:text-ink-slate" : ""}`}>{item}</span>
                        </div>
                    </button>
                ))}
            </div>
            <span style={{ transform: `translateX(${id * 100}%)`, width: `calc((1 / ${items.length}) * 100%)` }} className={style}></span>
        </>
    );
}

export default NavMenu;
