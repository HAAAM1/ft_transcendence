import { useTranslation } from "react-i18next";
import LegalLinks from "../components/layout/LegalLinks";
import { Link, useMatch } from "react-router";
import { ArrowUpIcon } from "@phosphor-icons/react";
import Logo from "../components/ui/Logo";
import LanguageSelect from "../components/ui/LanguageSelect";

const privacySections = [
  "account", "sharing", "activity", "messages", "sessions", "cookies",
  "integrations", "security", "storage", "choices", "contact", "changes",
];

const termsSections = ["account", "conduct", "content", "api", "moderation", "closing", "changes", "contact"];

function LegalPage()
{
  const terms = useMatch("/terms");
  const sections = terms ? termsSections : privacySections;
  const { t, i18n } = useTranslation(terms ? ["terms", "privacy"] : ["privacy"]);

  return (
    <div id="top" dir={i18n.dir()} lang={i18n.language}
      className="min-h-screen bg-light-bg text-ink-black dark:bg-dark-bg dark:text-ink-white">
      <main className="mx-auto max-w-6xl px-5 sm:px-10">
        <header className="flex flex-wrap items-center justify-between gap-4 border-b border-rule-light dark:border-rule-dim py-5">
          <Logo />
          <div className="order-last w-full md:order-none md:w-auto">
            <LegalLinks />
          </div>
          <LanguageSelect />
        </header>
        <div className="py-10 sm:py-14">
          <p className="text-sm font-semibold text-ink-gray dark:text-ink-slate">{t("updated")}</p>
          <h1 className="mt-3 font-display text-4xl sm:text-5xl font-extrabold">{t("title")}</h1>
          <p className="mt-5 max-w-3xl text-lg leading-8">{t("intro")}</p>
        </div>
        <div className="grid items-start gap-10 lg:grid-cols-[17rem_1fr] lg:gap-16">
          <nav aria-label={t("privacy:contents")} className="lg:sticky lg:top-6 lg:max-h-[90vh] lg:overflow-y-auto">
            <h2 className="font-bold">{t("privacy:contents")}</h2>
            <ol className="mt-3 grid sm:grid-cols-2 lg:grid-cols-1">
              {sections.map((section, index) => (
                <li key={section}>
                  <a href={`#${section}`} className="flex gap-3 py-2 text-sm hover:underline">
                    <span className="w-5 shrink-0 tabular-nums text-ink-gray dark:text-ink-slate">{index + 1}</span>
                    {t(`${section}.title`)}
                  </a>
                </li>
              ))}
            </ol>
          </nav>
          <article className="max-w-[72ch]">
            {sections.map((section, index) => (
              <section key={section} id={section} className="scroll-mt-6 border-b border-rule-light dark:border-rule-dim pb-8 mb-8">
                <h2 className="h2">{index + 1}. {t(`${section}.title`)}</h2>
                <p className="mt-4 leading-7">{t(`${section}.text`)}</p>
                <p className="mt-3 leading-7">{t(`${section}.detail`)}</p>
                {section === "integrations" && (
                  <a className="link inline-block mt-3" href="https://policies.google.com/privacy">{t("google")}</a>
                )}
                {section === "choices" && (
                  <Link className="link inline-block mt-3" to="/settings">{t("settings")}</Link>
                )}
              </section>
            ))}
            <a href="#top" className="inline-flex items-center gap-2 font-semibold hover:underline mb-12">
              <ArrowUpIcon /> {t("privacy:back")}
            </a>
          </article>
        </div>
      </main>
    </div>
  );
}

export default LegalPage;
