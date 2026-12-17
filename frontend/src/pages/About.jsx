import { Link } from "react-router-dom";
import { PlantIcon } from "../components/Icons";
import { useI18n } from "../i18n";

const SECTIONS = [
  ["about.missionTitle", "about.missionBody"],
  ["about.modelTitle", "about.modelBody"],
  ["about.stackTitle", "about.stackBody"],
  ["about.privacyTitle", "about.privacyBody"],
  ["about.limitsTitle", "about.limitsBody"],
  ["about.disclaimerTitle", "about.disclaimerBody"],
];

export default function About() {
  const { t } = useI18n();
  return (
    <div className="mx-auto max-w-4xl px-4 py-10">
      <header className="mb-8">
        <span className="mb-3 flex h-12 w-12 items-center justify-center rounded-2xl bg-brand-700 text-white">
          <PlantIcon className="h-6 w-6" />
        </span>
        <h1 className="section-title">{t("about.title")}</h1>
        <p className="mt-2 max-w-2xl text-slate-600">{t("about.intro")}</p>
      </header>

      <div className="grid gap-5 sm:grid-cols-2">
        {SECTIONS.map(([title, body]) => (
          <section key={title} className="card">
            <h2 className="mb-2 font-bold text-brand-900">{t(title)}</h2>
            <p className="text-sm leading-relaxed text-slate-600">{t(body)}</p>
          </section>
        ))}
      </div>

      <div className="mt-8 flex flex-wrap gap-3">
        <Link to="/detect" className="btn-primary">
          {t("home.cta")}
        </Link>
        <Link to="/library" className="btn-secondary">
          {t("home.ctaSecondary")}
        </Link>
      </div>
    </div>
  );
}
