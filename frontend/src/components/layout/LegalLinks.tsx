import { useTranslation } from "react-i18next";
import { NavLink } from "react-router";

export default function LegalLinks({ newTab = false }: { newTab?: boolean }) {
    const { t } = useTranslation(["privacy", "terms"]);
    return (
        <div className="flex flex-wrap justify-center gap-x-4 gap-y-2 text-sm text-ink-gray dark:text-ink-slate break-normal">
            {["privacy", "terms"].map(page => (
                <NavLink key={page} to={`/${page}`} target={newTab ? "_blank" : undefined} rel="noopener"
                    className="underline underline-offset-4 aria-[current=page]:font-bold aria-[current=page]:text-primary">
                    {t(`${page}:title`)}
                </NavLink>
            ))}
        </div>
    );
}
