import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';
import Backend from 'i18next-http-backend';
import LanguageDetector from 'i18next-browser-languagedetector';

i18n
  .use(Backend) // loads /locales/<language>/translation.json
  .use(LanguageDetector) // detects the user's language
  .use(initReactI18next)
  .init({
    fallbackLng: 'en',
    debug: true, // logs what i18next does; turn off in production
    ns : [],
    load: 'languageOnly',
    interpolation: {
      // React escapes what it renders; escape t() output yourself
      // before dangerouslySetInnerHTML
      escapeValue: false
    }
  });

export default i18n;
