import { useTranslation } from "react-i18next";

function SeparatorLine() {
    const {t} = useTranslation("seperator_line")
    return (
        <div className="flex w-full items-center text-ink-gray dark:text-ink-slate my-5">
            <hr className="w-1/2 h-px border-0 bg-ink-slate dark:bg-ink-gray" />
            <span className="px-2 text-xs whitespace-nowrap">{t("or")}</span>
            <hr className="w-1/2 h-px border-0 bg-ink-slate dark:bg-ink-gray" />
        </div>
    );
}

export default SeparatorLine;