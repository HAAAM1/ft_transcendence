import TopHeader from "./TopHeader";
import { useTranslation } from "react-i18next";

interface Language {
    code: string;
    label: string;
}

const LANGUAGES: Language[] = [
    { code: 'en', label: 'English' },
    { code: 'fr', label: 'Français' },
    { code: 'ar', label: 'العربية' },
];

interface LanguageSelectProps {
    value: string;
    onChange: (languageCode: string) => void;
}

function LanguageSwitcher({ value, onChange }: LanguageSelectProps) {
    const { t } = useTranslation("change_lang");
    return (
        <>
            <TopHeader title={t("title")} />
            <section className="flex justify-between p-4">
                <label htmlFor="language-selector" className="h3">
                    Select Language
                </label>
                <select
                    id="language-selector"
                    // value={value}
                    onChange={(e) => onChange(e.target.value)}
                >
                    {LANGUAGES.map((lang) => (
                        <option key={lang.code} value={lang.code}>
                            {lang.label}
                        </option>
                    ))}
                </select>
            </section>
        </>
    );
}

export default LanguageSwitcher;