import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';
import en from './lang/en.json';
import fa from './lang/fa.json';

const loaders = import.meta.glob(['./lang/*.json', '!./lang/en.json', '!./lang/fa.json'], { import: 'default' });
const resources = { en: { translation: en }, fa: { translation: fa } };
const languages = new Set([...Object.keys(resources), ...Object.keys(loaders).map(path => path.slice(7, -5))]);

const normalize = value => String(value || '').replace('-', '_');
const migratedSaved = Object.keys(window.localStorage)
  .filter(key => key.endsWith('_language'))
  .map(key => normalize(window.localStorage.getItem(key)))
  .find(value => languages.has(value));
const saved = normalize(window.localStorage.getItem('pvnetwork_language') || migratedSaved);
const browser = normalize(window.navigator.language);
const initial = languages.has(saved) ? saved
  : languages.has(browser) ? browser
    : languages.has(browser.split('_')[0]) ? browser.split('_')[0] : 'en';

const applyDocumentLanguage = language => {
  const normalized = normalize(language);
  document.documentElement.lang = normalized.replace('_', '-');
  document.documentElement.dir = ['fa', 'ar'].includes(normalized) ? 'rtl' : 'ltr';
  document.documentElement.dataset.language = normalized;
};

i18n.use(initReactI18next).init({
  resources,
  lng: 'en',
  fallbackLng: 'en',
  supportedLngs: [...languages],
  load: 'currentOnly',
  returnEmptyString: false,
  interpolation: { escapeValue: false },
});

// Never issue a request for a path supplied by local storage or a URL.
let selection = 0;
export async function changePanelLanguage(language) {
  if (!languages.has(language)) return false;
  const request = ++selection;
  if (!i18n.hasResourceBundle(language, 'translation')) {
    const catalog = await loaders[`./lang/${language}.json`]();
    i18n.addResourceBundle(language, 'translation', catalog);
  }
  if (request !== selection) return false;
  await i18n.changeLanguage(language);
  return true;
}

applyDocumentLanguage('en');
i18n.on('languageChanged', language => {
  const normalized = normalize(language);
  applyDocumentLanguage(normalized);
  window.localStorage.setItem('pvnetwork_language', normalized);
});

// English stays usable when a secondary language file is temporarily unavailable.
export const languageReady = changePanelLanguage(initial).catch(() => false);
export const t = (key, options) => i18n.t(key, options);
export default i18n;
