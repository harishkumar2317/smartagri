/* eslint-disable react-refresh/only-export-components */
import { createContext, useContext, useEffect, useMemo, useState } from "react";
import en from "./en.json";
import hi from "./hi.json";
import ta from "./ta.json";

const RESOURCES = { en, ta, hi };
const STORAGE_KEY = "smartagri.lang";

/** Read a nested key such as ``nav.home`` from a translation object. */
export function lookup(resource, path) {
  return path.split(".").reduce((acc, key) => (acc && typeof acc === "object" && key in acc ? acc[key] : undefined), resource);
}

const I18nContext = createContext(null);

export function I18nProvider({ children }) {
  const [lang, setLang] = useState(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (saved && RESOURCES[saved]) return saved;
    } catch {
      // localStorage can be unavailable (private mode) - fall back to English
    }
    return "en";
  });

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, lang);
    } catch {
      // ignore
    }
    document.documentElement.lang = lang;
  }, [lang]);

  const value = useMemo(() => {
    const current = RESOURCES[lang] ?? en;
    const t = (key, fallback) => {
      const translated = lookup(current, key);
      if (typeof translated === "string") return translated;
      const english = lookup(en, key);
      if (typeof english === "string") return english;
      return fallback ?? key;
    };
    const tm = (key) => {
      const translated = lookup(current, key);
      if (Array.isArray(translated)) return translated;
      const english = lookup(en, key);
      return Array.isArray(english) ? english : null;
    };
    const has = (key) => lookup(current, key) !== undefined;
    return { lang, setLang, t, tm, has };
  }, [lang]);

  return <I18nContext.Provider value={value}>{children}</I18nContext.Provider>;
}

export function useI18n() {
  const context = useContext(I18nContext);
  if (!context) throw new Error("useI18n must be used inside <I18nProvider>");
  return context;
}
