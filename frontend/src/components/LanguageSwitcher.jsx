import { useI18n } from "../i18n";
import { GlobeIcon } from "./Icons";

const LANGUAGES = [
  { code: "en", label: "English" },
  { code: "ta", label: "தமிழ்" },
  { code: "hi", label: "हिन्दी" },
];

export default function LanguageSwitcher() {
  const { lang, setLang, t } = useI18n();
  return (
    <label className="flex items-center gap-1.5 text-sm">
      <span className="sr-only">{t("common.language")}</span>
      <GlobeIcon className="h-4 w-4 text-leaf-700" />
      <select
        value={lang}
        onChange={(event) => setLang(event.target.value)}
        className="rounded-lg border border-leaf-200 bg-white px-2 py-1.5 text-sm text-slate-700 focus:border-leaf-500"
      >
        {LANGUAGES.map((language) => (
          <option key={language.code} value={language.code}>
            {language.label}
          </option>
        ))}
      </select>
    </label>
  );
}
