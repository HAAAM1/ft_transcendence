import TopHeader from "../../../components/layout/TopHeader";
import { useTranslation } from "react-i18next";
import { CaretDownIcon as CaretDown } from "@phosphor-icons/react";

interface Language {
    code: string;
    label: string;
}

export const languages: Language[] = [
    { code: 'en', label: 'English' },
    { code: 'fr', label: 'Français' },
    { code: 'ar', label: 'العربية' },
];

function LanguageSwitcher() {
    const { t , i18n } = useTranslation("change_lang");
    return (
        <>
            <TopHeader title={t("title")} />
            <section className="flex justify-between items-center p-4 border-b border-inherit">
                <label htmlFor="language-selector" className="h3">
                    Select Language
                </label>
                <div className="relative border-inherit">
                    <select className="border-2 pe-15 ps-4 py-2 rounded-3xl appearance-none border-inherit focus:outline-none focus:border-primary"
                        id="language-selector"
                        value={i18n.language}
                        onChange={(e) => {i18n.changeLanguage(e.target.value)}}
                    >
                        {languages.map((lang) => (
                            <option key={lang.code} value={lang.code} className="bg-light-bg dark:bg-dark-bg">
                                {lang.label}
                            </option>
                        ))}
                    </select>
                    <CaretDown size={12} className="absolute top-[40%] inset-e-4"/>
                </div>
            </section>
        </>
    );
}

export default LanguageSwitcher;