import { EchosBrand } from "../components/ui/Logo";
import LegalLinks from "../components/layout/LegalLinks";
import { Outlet } from "react-router";
import { useTranslation } from "react-i18next";
import LanguageSelect from "../components/ui/LanguageSelect";

export default function AuthLayout()
{
  const { i18n } = useTranslation("privacy");

  return (
    <main dir={i18n.dir()} lang={i18n.language} className="flex min-h-dvh flex-col px-6 sm:px-10 lg:p-5 lg:px-15 bg-light-bg text-ink-black dark:bg-dark-bg dark:text-ink-white">
      <div className="flex items-center justify-between flex-wrap gap-2 py-5">
        <EchosBrand />
        <LanguageSelect />
      </div>
      <div className="mx-auto my-auto w-full max-w-[25rem] py-1 lg:py-10">
        <Outlet />
      </div>
      <footer className="py-5 text-center text-sm text-ink-gray dark:text-ink-slate">
        <LegalLinks newTab />
      </footer>
    </main>
  );
}
