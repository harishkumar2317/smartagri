import { Link } from "react-router-dom";
import { useI18n } from "../i18n";
import { AlertIcon, CameraIcon, CheckIcon, PlantIcon, SearchIcon, UploadIcon } from "../components/Icons";

const FEATURES = [
  { icon: CameraIcon, title: "home.feature1Title", body: "home.feature1Body" },
  { icon: SearchIcon, title: "home.feature2Title", body: "home.feature2Body" },
  { icon: CheckIcon, title: "home.feature3Title", body: "home.feature3Body" },
];

const STEPS = [
  { icon: UploadIcon, title: "home.step1Title", body: "home.step1Body" },
  { icon: PlantIcon, title: "home.step2Title", body: "home.step2Body" },
  { icon: CheckIcon, title: "home.step3Title", body: "home.step3Body" },
];

const CROPS = ["Apple", "Corn", "Grape", "Pepper", "Potato", "Tomato"];

export default function Home() {
  const { t } = useI18n();
  return (
    <div>
      <section className="relative overflow-hidden bg-gradient-to-br from-brand-800 via-brand-700 to-brand-600 text-white">
        <div className="pointer-events-none absolute -right-16 -top-16 h-72 w-72 rounded-full bg-white/10" aria-hidden="true" />
        <div className="pointer-events-none absolute -bottom-24 right-32 h-56 w-56 rounded-full bg-brand-400/20" aria-hidden="true" />
        <div className="relative mx-auto grid max-w-6xl gap-10 px-4 py-16 sm:py-20 lg:grid-cols-[1.15fr_0.85fr] lg:items-center">
          <div>
            <span className="badge bg-white/15 text-brand-50">
              <PlantIcon className="h-4 w-4" /> {t("tagline")}
            </span>
            <h1 className="mt-4 text-4xl font-extrabold leading-tight tracking-tight sm:text-5xl">{t("home.title")}</h1>
            <p className="mt-4 max-w-xl text-lg text-brand-50/90">{t("home.subtitle")}</p>
            <div className="mt-8 flex flex-wrap gap-3">
              <Link
                to="/detect"
                className="inline-flex items-center gap-2 rounded-xl bg-white px-6 py-3 font-semibold text-brand-800 shadow transition hover:bg-brand-50"
              >
                <CameraIcon /> {t("home.cta")}
              </Link>
              <Link
                to="/library"
                className="inline-flex items-center gap-2 rounded-xl border border-white/40 px-6 py-3 font-semibold text-white transition hover:bg-white/10"
              >
                <SearchIcon /> {t("home.ctaSecondary")}
              </Link>
            </div>
            <p className="mt-6 text-sm text-brand-100/80">{t("home.trustedNote")}</p>
          </div>

          <div className="hidden justify-center lg:flex" aria-hidden="true">
            <div className="relative flex h-64 w-64 items-center justify-center rounded-[3rem] bg-white/10 backdrop-blur">
              <PlantIcon className="h-32 w-32 text-brand-100" />
              <span className="absolute -bottom-4 -right-4 flex h-16 w-16 items-center justify-center rounded-2xl bg-white text-brand-700 shadow-lg">
                <CameraIcon className="h-8 w-8" />
              </span>
            </div>
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-6xl px-4 py-14">
        <h2 className="section-title text-center">{t("home.featuresTitle")}</h2>
        <div className="mt-8 grid gap-5 md:grid-cols-3">
          {FEATURES.map(({ icon: Icon, title, body }) => (
            <article key={title} className="card">
              <span className="mb-4 flex h-11 w-11 items-center justify-center rounded-xl bg-brand-100 text-brand-700">
                <Icon />
              </span>
              <h3 className="text-lg font-bold text-brand-900">{t(title)}</h3>
              <p className="mt-1 text-sm text-slate-600">{t(body)}</p>
            </article>
          ))}
        </div>
      </section>

      <section className="bg-white py-14">
        <div className="mx-auto max-w-6xl px-4">
          <h2 className="section-title text-center">{t("home.howTitle")}</h2>
          <ol className="mt-8 grid gap-6 md:grid-cols-3">
            {STEPS.map(({ icon: Icon, title, body }, index) => (
              <li key={title} className="relative rounded-2xl border border-brand-100 bg-brand-50/50 p-6">
                <span className="absolute -top-3 left-6 flex h-7 w-7 items-center justify-center rounded-full bg-brand-700 text-sm font-bold text-white">
                  {index + 1}
                </span>
                <Icon className="mb-3 mt-1 h-6 w-6 text-brand-700" />
                <h3 className="font-bold text-brand-900">{t(title)}</h3>
                <p className="mt-1 text-sm text-slate-600">{t(body)}</p>
              </li>
            ))}
          </ol>
        </div>
      </section>

      <section className="mx-auto max-w-6xl px-4 py-14">
        <div className="grid gap-8 rounded-2xl bg-white p-8 shadow-card md:grid-cols-2 md:items-center">
          <div>
            <h2 className="section-title">{t("home.cropsTitle")}</h2>
            <p className="mt-2 text-slate-600">{t("home.cropsBody")}</p>
            <div className="mt-4 flex flex-wrap gap-2">
              {CROPS.map((crop) => (
                <span key={crop} className="badge bg-brand-100 text-brand-800">
                  {crop}
                </span>
              ))}
            </div>
          </div>
          <div className="flex items-start gap-3 rounded-xl bg-amber-50 p-4 text-sm text-amber-900">
            <AlertIcon className="mt-0.5 h-5 w-5 shrink-0" />
            <p>{t("home.disclaimer")}</p>
          </div>
        </div>
      </section>
    </div>
  );
}
