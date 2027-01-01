import { GlobeIcon } from "@phosphor-icons/react";
import { useTranslation } from "react-i18next";
import { languages } from "../../features/settings/components/LanguageSwitcher";
import IconSelect from "./IconSelect";

export default function LanguageSelect()
{
  const { t, i18n } = useTranslation("privacy");

  return (
    <IconSelect
      icon={GlobeIcon}
      label={t("language")}
      value={i18n.language}
      onChange={code => i18n.changeLanguage(code)}
      options={languages.map(({ code, label }) => ({ value: code, label }))}
    />
  );
}
