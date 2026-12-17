import { useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { mediaUrl } from "../api/client";
import ConfidenceBar from "../components/ConfidenceBar";
import DiseaseTabs from "../components/DiseaseTabs";
import { AlertIcon, CheckIcon, DownloadIcon, InfoIcon, PlantIcon } from "../components/Icons";
import SeverityBadge from "../components/SeverityBadge";
import { EmptyState } from "../components/States";
import TopPredictions from "../components/TopPredictions";
import { useI18n } from "../i18n";
import { localizeDiseaseName, localizeRecommendations } from "../i18n/localize";
import { openPrintableReport } from "../utils/report";

const RESULT_KEY = "smartagri.lastResult";

function readResult(location) {
  if (location.state?.prediction) return location.state;
  try {
    const raw = sessionStorage.getItem(RESULT_KEY);
    if (raw) return JSON.parse(raw);
  } catch {
    // corrupted storage - fall through to the empty state
  }
  return null;
}

function ActionSection({ title, items, numbered = false }) {
  if (!items?.length) return null;
  return (
    <section>
      <h4 className="mb-2 text-sm font-bold uppercase tracking-wide text-brand-800">{title}</h4>
      {numbered ? (
        <ol className="space-y-2">
          {items.map((item, index) => (
            <li key={item} className="flex gap-2 text-sm text-slate-700">
              <span className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-brand-700 text-[11px] font-bold text-white">
                {index + 1}
              </span>
              {item}
            </li>
          ))}
        </ol>
      ) : (
        <ul className="space-y-1.5 text-sm text-slate-700">
          {items.map((item) => (
            <li key={item} className="flex gap-2">
              <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-brand-500" aria-hidden="true" />
              {item}
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

export default function Result() {
  const i18n = useI18n();
  const { t } = i18n;
  const location = useLocation();
  const result = readResult(location);
  const [reportError, setReportError] = useState("");

  if (!result?.prediction) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-16">
        <EmptyState
          title={t("result.notFound")}
          hint={t("result.notFoundBody")}
          action={
            <Link to="/detect" className="btn-primary mt-4">
              {t("detect.title")}
            </Link>
          }
        />
      </div>
    );
  }

  const { prediction, preview } = result;
  const diseaseName = localizeDiseaseName(prediction.class_id, prediction.disease, i18n);
  const recommendations = localizeRecommendations(prediction.recommendations, prediction.class_id, i18n);
  const severity = prediction.severity || {};
  const info = prediction.disease_info;
  const originalSrc = preview || mediaUrl(prediction.image_url);

  function onReport() {
    setReportError("");
    const opened = openPrintableReport({ prediction, preview: originalSrc, recommendations, diseaseName });
    if (!opened) setReportError(t("result.reportBlocked"));
  }

  return (
    <div className="mx-auto max-w-6xl px-4 py-10">
      <div className="mb-6 flex flex-wrap items-start justify-between gap-3">
        <div>
          <h1 className="section-title">{t("result.title")}</h1>
          <p className="mt-1 text-slate-600">{t("result.subtitle")}</p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button type="button" className="btn-secondary" onClick={onReport}>
            <DownloadIcon /> {t("result.downloadReport")}
          </button>
          <Link to="/detect" className="btn-primary">
            {t("result.newScan")}
          </Link>
        </div>
      </div>

      {reportError && (
        <p role="alert" className="mb-4 rounded-xl bg-amber-50 px-4 py-3 text-sm text-amber-800">
          {reportError}
        </p>
      )}

      {(prediction.uncertain || prediction.is_healthy) && (
        <div
          className={`mb-6 flex items-start gap-3 rounded-2xl border p-4 ${
            prediction.uncertain
              ? "border-amber-200 bg-amber-50 text-amber-900"
              : "border-brand-200 bg-brand-50 text-brand-900"
          }`}
        >
          {prediction.uncertain ? (
            <AlertIcon className="mt-0.5 h-5 w-5 shrink-0" />
          ) : (
            <CheckIcon className="mt-0.5 h-5 w-5 shrink-0" />
          )}
          <div>
            <p className="font-semibold">
              {prediction.unsupported
                ? t("result.unsupportedTitle")
                : prediction.uncertain
                  ? t("result.lowConfidenceTitle")
                  : t("result.healthyBadge")}
            </p>
            <p className="text-sm">
              {prediction.unsupported
                ? t("result.unsupportedBody")
                : prediction.uncertain
                  ? t("result.lowConfidenceBody")
                  : prediction.message}
            </p>
            {prediction.uncertain && (
              <Link to="/library" className="mt-2 inline-block text-sm font-semibold underline underline-offset-2">
                {t("result.browseLibrary")}
              </Link>
            )}
          </div>
        </div>
      )}

      <div className="grid gap-6 md:grid-cols-2">
        <figure className="card">
          <figcaption className="mb-2 text-sm font-semibold text-slate-500">{t("result.original")}</figcaption>
          <img
            src={originalSrc}
            alt={t("result.uploadedAlt")}
            className="aspect-square w-full rounded-xl bg-brand-50 object-contain"
          />
        </figure>
        <figure className="card">
          <figcaption className="mb-2 text-sm font-semibold text-slate-500">{t("result.gradcam")}</figcaption>
          {prediction.gradcam_image ? (
            <img
              src={prediction.gradcam_image}
              alt={t("result.gradcamAlt")}
              className="aspect-square w-full rounded-xl object-contain"
            />
          ) : (
            <div className="flex aspect-square items-center justify-center rounded-xl bg-brand-50 text-sm text-slate-400">
              {t("common.noData")}
            </div>
          )}
        </figure>
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-[1.15fr_0.85fr]">
        <section className="card">
          <div className="flex flex-wrap items-center gap-3">
            <span className="flex h-12 w-12 items-center justify-center rounded-2xl bg-brand-100 text-brand-700">
              <PlantIcon className="h-6 w-6" />
            </span>
            <div>
              <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">{t("result.diagnosis")}</p>
              <h2 className="text-xl font-bold text-brand-900">
                {prediction.crop} · {diseaseName}
              </h2>
            </div>
            <div className="ml-auto flex flex-wrap gap-2">
              <SeverityBadge level={severity.level} label={t(`severity.${severity.level}`, severity.level)} />
              {prediction.uncertain && (
                <span className="badge bg-amber-100 text-amber-800">{t("result.uncertainBadge")}</span>
              )}
            </div>
          </div>

          <div className="mt-5 grid gap-4 sm:grid-cols-2">
            <ConfidenceBar value={prediction.confidence} threshold={prediction.threshold} label={t("result.confidence")} />
            <div>
              <div className="mb-1 flex justify-between text-sm">
                <span className="text-slate-600">{t("result.affectedArea")}</span>
                <span className="font-semibold text-brand-800">
                  {Math.round((severity.affected_area_ratio || 0) * 100)}%
                </span>
              </div>
              <div className="h-2.5 overflow-hidden rounded-full bg-brand-100">
                <div
                  className="h-full rounded-full bg-earth-500"
                  style={{ width: `${Math.round((severity.affected_area_ratio || 0) * 100)}%` }}
                />
              </div>
            </div>
          </div>

          <div className="mt-6">
            <h3 className="mb-3 text-sm font-bold uppercase tracking-wide text-slate-500">{t("result.top3")}</h3>
            <TopPredictions
              items={prediction.top3}
              threshold={prediction.threshold}
              renderName={(item) => `${item.crop} · ${localizeDiseaseName(item.class_id, item.disease, i18n)}`}
            />
          </div>
        </section>

        <section className="card">
          <h3 className="mb-3 text-lg font-bold text-brand-900">{t("result.recommendations")}</h3>
          <p className="mb-4 rounded-xl bg-brand-50 p-3 text-sm font-medium text-brand-900">{recommendations.summary}</p>
          <div className="space-y-5">
            <ActionSection title={t("result.immediate")} items={recommendations.immediate_actions} numbered />
            <ActionSection title={t("result.preventive")} items={recommendations.preventive_measures} />
            <ActionSection title={t("result.longTerm")} items={recommendations.long_term_practices} />
            <ActionSection title={t("result.consultOfficer")} items={recommendations.consult_officer_when} />
          </div>
        </section>
      </div>

      {info && (
        <section className="card mt-6">
          <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
            <h3 className="text-lg font-bold text-brand-900">{t("result.diagnosis")}</h3>
            <p className="text-sm text-slate-500">
              <span className="font-semibold">{t("result.pathogen")}:</span> <span className="italic">{info.pathogen}</span>
            </p>
          </div>
          <DiseaseTabs entry={info} t={t} />
        </section>
      )}

      <p className="mt-8 flex items-start gap-2 rounded-xl bg-white p-4 text-xs text-slate-500 shadow-card">
        <InfoIcon className="mt-0.5 h-4 w-4 shrink-0" /> {t("footer.disclaimer")}
      </p>
    </div>
  );
}
