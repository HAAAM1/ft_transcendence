function NavMenu({ items }) {
    const style = "border-b-3 border-primary rounded-full"
    return (
        <nav>
            <ul className="flex">
                {items && items.map((item, index) => (
                    <li tabIndex={0} key={index} className="flex justify-center flex-1 pill p-0 rounded-none">
                        <div className="flex flex-col">
                            <span className={`py-4 text-sm font-bold ${index !== 0 ? "text-ink-gray dark:text-ink-slate" : ""}`}>{item}</span>
                            <span className={index === 0 ? style : ""}></span>
                        </div>
                    </li>
                ))}
            </ul>
        </nav>
    );
}

export default NavMenu;