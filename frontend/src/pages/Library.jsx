import { useEffect, useState } from "react";
import { getDiseases, mediaUrl } from "../api/client";
import { SearchIcon, XIcon } from "../components/Icons";
import SeverityBadge from "../components/SeverityBadge";
import { EmptyState, ErrorState, LoadingState } from "../components/States";
import { useAsync } from "../hooks/useAsync";
import { useI18n } from "../i18n";

const TYPES = ["fungal", "bacterial", "viral", "pest", "healthy"];

function DetailBlock({ title, children }) {
  return (
    <div>
      <h5 className="text-xs font-bold uppercase tracking-wide text-brand-800">{title}</h5>
      <div className="mt-1 text-sm text-slate-600">{children}</div>
    </div>
  );
}

function Bullets({ items }) {
  return (
    <ul className="list-disc space-y-0.5 pl-4">
      {items.map((item) => (
        <li key={item}>{item}</li>
      ))}
    </ul>
  );
}

function DiseaseCard({ entry, t }) {
  const [open, setOpen] = useState(false);
  const practices = entry.recommended_practices || {};
  const chemical = entry.chemical_treatment || {};
  return (
    <article className="card">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="flex min-w-0 items-start gap-3">
          {entry.image_urls?.length > 0 && (
            <img
              src={mediaUrl(entry.image_urls[0])}
              alt={`${entry.crop} ${entry.disease} reference`}
              className="h-16 w-16 shrink-0 rounded-xl border border-brand-100 object-cover"
              loading="lazy"
            />
          )}
          <div>
            <h3 className="text-lg font-bold text-brand-900">
              {entry.crop} · {entry.disease}
            </h3>
            <p className="text-sm italic text-slate-500">{entry.pathogen}</p>
          </div>
        </div>
        <div className="flex flex-wrap gap-2">
          <span className="badge bg-brand-100 text-brand-800">{t(`diseaseTypes.${entry.type}`, entry.type)}</span>
          <SeverityBadge level={entry.severity?.level} label={t(`severity.${entry.severity?.level}`, entry.severity?.level)} />
          <span className="badge bg-earth-100 text-earth-800">{entry.category}</span>
          <span
            className={`badge ${entry.model_supported ? "bg-brand-700 text-white" : "bg-slate-100 text-slate-600"}`}
          >
            {entry.model_supported ? t("library.modelSupported") : t("library.referenceOnly")}
          </span>
        </div>
      </div>

      <div className="mt-4 grid gap-4 text-sm sm:grid-cols-2">
        <DetailBlock title={t("result.tabs.symptoms")}>
          <Bullets items={entry.symptoms.slice(0, 3)} />
        </DetailBlock>
        <DetailBlock title={t("result.tabs.prevention")}>
          <Bullets items={entry.preventive_measures.slice(0, 3)} />
        </DetailBlock>
      </div>

      <button
        type="button"
        className="mt-4 text-sm font-semibold text-brand-700 underline-offset-2 hover:underline"
        aria-expanded={open}
        onClick={() => setOpen((value) => !value)}
      >
        {open ? t("common.hideDetails") : t("common.viewDetails")}
      </button>

      {open && (
        <div className="mt-4 border-t border-brand-100 pt-4">
          {entry.image_urls?.length > 0 ? (
            <div className="mb-4">
              <h5 className="text-xs font-bold uppercase tracking-wide text-brand-800">
                {t("library.referenceImages")}
              </h5>
              <div className="mt-2 flex flex-wrap gap-2">
                {entry.image_urls.map((url, index) => (
                  <img
                    key={url}
                    src={mediaUrl(url)}
                    alt={`${entry.disease} symptoms on ${entry.crop} (reference ${index + 1})`}
                    className="h-24 w-24 rounded-lg border border-brand-100 object-cover"
                    loading="lazy"
                  />
                ))}
              </div>
            </div>
          ) : (
            <p className="mb-4 text-xs text-slate-400">{t("library.noReferenceImage")}</p>
          )}
          <div className="grid gap-4 text-sm sm:grid-cols-2">
          <DetailBlock title={t("result.tabs.causes")}>
            <Bullets items={entry.causes} />
          </DetailBlock>
          <DetailBlock title={t("result.favourable")}>
            <Bullets items={entry.favourable_conditions} />
          </DetailBlock>
          <DetailBlock title={t("result.spread")}>
            <p>{entry.spread}</p>
          </DetailBlock>
          <DetailBlock title={t("result.tabs.treatment")}>
            <p className="font-semibold text-slate-700">{t("result.organic")}</p>
            <Bullets items={entry.organic_treatment} />
            {chemical.active_ingredients?.length > 0 && (
              <>
                <p className="mt-2 font-semibold text-slate-700">{t("result.chemical")}</p>
                <Bullets items={chemical.active_ingredients} />
              </>
            )}
            <p className="mt-2 rounded-lg bg-amber-50 p-2 text-xs text-amber-900">{chemical.safety_note}</p>
          </DetailBlock>
          <DetailBlock title={t("result.practices")}>
            <p>{practices.crop_rotation}</p>
            <p>{practices.spacing}</p>
            <p>{practices.irrigation}</p>
            {practices.resistant_varieties?.length > 0 && (
              <p>
                <span className="font-semibold">{t("result.resistantVarieties")}: </span>
                {practices.resistant_varieties.join(", ")}
              </p>
            )}
          </DetailBlock>
          <DetailBlock title={t("result.consult")}>
            <Bullets items={entry.consult_agricultural_officer_when} />
          </DetailBlock>
          </div>
        </div>
      )}
    </article>
  );
}

export default function Library() {
  const { t } = useI18n();
  const [query, setQuery] = useState("");
  const [debounced, setDebounced] = useState("");
  const [crop, setCrop] = useState("");
  const [type, setType] = useState("");
  const [category, setCategory] = useState("");

  useEffect(() => {
    const id = setTimeout(() => setDebounced(query.trim()), 300);
    return () => clearTimeout(id);
  }, [query]);

  const { data, loading, error, reload } = useAsync(
    () => getDiseases({ q: debounced, crop, type, category }),
    [debounced, crop, type, category]
  );
  const { data: allEntries } = useAsync(() => getDiseases(), []);
  const crops = [...new Set((allEntries || []).map((entry) => entry.crop))].sort();
  const categories = [...new Set((allEntries || []).map((entry) => entry.category).filter(Boolean))].sort();

  return (
    <div className="mx-auto max-w-5xl px-4 py-10">
      <header className="mb-6">
        <h1 className="section-title">{t("library.title")}</h1>
        <p className="mt-2 max-w-2xl text-slate-600">{t("library.subtitle")}</p>
      </header>

      <div className="card mb-6 space-y-4">
        <div className="relative">
          <label htmlFor="library-search" className="sr-only">
            {t("common.search")}
          </label>
          <SearchIcon className="pointer-events-none absolute left-3 top-1/2 h-5 w-5 -translate-y-1/2 text-slate-400" />
          <input
            id="library-search"
            className="input pl-10"
            placeholder={t("library.searchPlaceholder")}
            value={query}
            onChange={(event) => setQuery(event.target.value)}
          />
          {query && (
            <button
              type="button"
              onClick={() => setQuery("")}
              className="absolute right-2 top-1/2 -translate-y-1/2 rounded-full p-1.5 text-slate-400 hover:bg-brand-50 hover:text-brand-700"
              aria-label={t("common.clear")}
            >
              <XIcon className="h-4 w-4" />
            </button>
          )}
        </div>

        <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
          <label className="flex items-center gap-2 text-sm text-slate-600">
            <span className="shrink-0">{t("library.filterCrop")}</span>
            <select className="input py-2" value={crop} onChange={(event) => setCrop(event.target.value)}>
              <option value="">{t("library.allCrops")}</option>
              {crops.map((name) => (
                <option key={name} value={name}>
                  {name}
                </option>
              ))}
            </select>
          </label>

          <label className="flex items-center gap-2 text-sm text-slate-600">
            <span className="shrink-0">{t("library.filterCategory")}</span>
            <select className="input py-2" value={category} onChange={(event) => setCategory(event.target.value)}>
              <option value="">{t("library.allCategories")}</option>
              {categories.map((name) => (
                <option key={name} value={name}>
                  {name}
                </option>
              ))}
            </select>
          </label>

          <div className="flex flex-wrap gap-1.5" role="group" aria-label={t("library.filterType")}>
            {[["", t("library.allTypes")], ...TYPES.map((item) => [item, t(`diseaseTypes.${item}`)])].map(
              ([value, label]) => (
                <button
                  key={value || "all"}
                  type="button"
                  onClick={() => setType(value)}
                  aria-pressed={type === value}
                  className={`rounded-full px-3 py-1.5 text-xs font-semibold transition ${
                    type === value ? "bg-brand-700 text-white" : "bg-brand-50 text-brand-800 hover:bg-brand-100"
                  }`}
                >
                  {label}
                </button>
              )
            )}
          </div>
        </div>
      </div>

      {loading && <LoadingState message={t("common.loading")} />}
      {error && !loading && <ErrorState message={`${t("library.error")} ${error}`} onRetry={reload} retryLabel={t("common.retry")} />}
      {!loading && !error && data?.length === 0 && (
        <EmptyState title={t("library.empty")} hint={t("library.emptyHint")} />
      )}
      {!loading && !error && data?.length > 0 && (
        <>
          <p className="mb-3 text-sm text-slate-500">
            {data.length} {t("library.entries")}
          </p>
          <div className="space-y-4">
            {data.map((entry) => (
              <DiseaseCard key={entry.id} entry={entry} t={t} />
            ))}
          </div>
        </>
      )}
    </div>
  );
}
