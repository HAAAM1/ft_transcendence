import { CaretDownIcon, GlobeIcon } from "@phosphor-icons/react";
import { useTranslation } from "react-i18next";
import { languages } from "../../features/settings/components/LanguageSwitcher";

export default function LanguageSelect() {
  const { t, i18n } = useTranslation("privacy");

  return (
    <div className="relative flex items-center">
      <GlobeIcon size={20} className="pointer-events-none absolute inset-s-4 text-primary" />
      <select
        aria-label={t("language")}
        className="h-11 cursor-pointer appearance-none rounded-full border border-rule-light bg-card-light ps-11 pe-10 text-sm font-semibold transition-colors hover:border-primary focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary dark:border-rule-dim dark:bg-card-dim dark:hover:border-primary"
        value={i18n.language}
        onChange={event => i18n.changeLanguage(event.target.value)}
      >
        {languages.map(language => (
          <option className="bg-light-bg dark:bg-dark-bg" key={language.code} value={language.code}>
            {language.label}
          </option>
        ))}
      </select>
      <CaretDownIcon size={14} weight="bold" className="pointer-events-none absolute inset-e-4" />
    </div>
  );
}
