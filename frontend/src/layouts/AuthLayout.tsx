import { Link, Outlet } from "react-router";
import { useTranslation } from "react-i18next";
import { GlobeIcon } from "@phosphor-icons/react";
import { languages } from "../features/settings/components/LanguageSwitcher";

export default function AuthLayout()
{
  const { t, i18n } = useTranslation("privacy");

  return (
    <main dir={i18n.dir()} lang={i18n.language} className="flex min-h-dvh flex-col px-6 sm:px-10 lg:p-5 lg:px-15 bg-light-bg text-ink-black dark:bg-dark-bg dark:text-ink-white">
      <div className="flex items-center justify-between py-5">
        <img src="/logo.svg" alt="Echos" className="size-10" />
        <label className="flex items-center gap-2 text-sm font-medium text-ink-gray dark:text-ink-slate">
          <GlobeIcon size={18} />
          <select className="cursor-pointer bg-light-bg dark:bg-dark-bg" aria-label={t("language")} value={i18n.language}
            onChange={event => i18n.changeLanguage(event.target.value)}>
            {languages.map(language => (
              <option key={language.code} value={language.code}>{language.label}</option>
            ))}
          </select>
        </label>
      </div>
      <div className="mx-auto my-auto w-full max-w-[25rem] py-1 lg:py-10">
        <Outlet />
      </div>
      <footer className="py-5 text-center text-sm text-ink-gray dark:text-ink-slate">
        <Link className="underline underline-offset-4" to="/privacy" target="_blank" rel="noopener">{t("title")}</Link>
      </footer>
    </main>
  );
}
