import { useState } from "react";
import { Link } from "react-router-dom";
import { deleteHistory, getHistory, mediaUrl } from "../api/client";
import { ClockIcon, TrashIcon } from "../components/Icons";
import SeverityBadge from "../components/SeverityBadge";
import { EmptyState, ErrorState, LoadingState } from "../components/States";
import { useAsync } from "../hooks/useAsync";
import { useI18n } from "../i18n";

const PAGE_SIZE = 10;

export default function History() {
  const { t } = useI18n();
  const [limit, setLimit] = useState(PAGE_SIZE);
  const [deletingId, setDeletingId] = useState(null);
  const [notice, setNotice] = useState("");
  const { data, loading, error, reload } = useAsync(() => getHistory({ limit, offset: 0 }), [limit]);

  async function onDelete(id) {
    if (!window.confirm(t("history.confirmDelete"))) return;
    setDeletingId(id);
    setNotice("");
    try {
      await deleteHistory(id);
      setNotice(t("history.deleted"));
      reload();
    } catch (err) {
      setNotice(err.message);
    } finally {
      setDeletingId(null);
    }
  }

  return (
    <div className="mx-auto max-w-5xl px-4 py-10">
      <header className="mb-6">
        <h1 className="section-title">{t("history.title")}</h1>
        <p className="mt-2 max-w-2xl text-slate-600">{t("history.subtitle")}</p>
      </header>

      {notice && (
        <p role="status" className="mb-4 rounded-xl bg-brand-50 px-4 py-3 text-sm text-brand-900">
          {notice}
        </p>
      )}

      {loading && <LoadingState message={t("common.loading")} />}
      {error && !loading && <ErrorState message={error} onRetry={reload} retryLabel={t("common.retry")} />}

      {!loading && !error && data?.items?.length === 0 && (
        <EmptyState
          title={t("history.empty")}
          hint={t("history.emptyHint")}
          action={
            <Link to="/detect" className="btn-primary mt-3">
              {t("detect.title")}
            </Link>
          }
        />
      )}

      {!loading && !error && data?.items?.length > 0 && (
        <>
          <p className="mb-3 text-sm text-slate-500">
            {t("history.showing")} {data.items.length} / {data.total}
          </p>
          <ul className="space-y-3">
            {data.items.map((item) => (
              <li key={item.id} className="card flex flex-col gap-4 sm:flex-row sm:items-center">
                <img
                  src={mediaUrl(item.thumbnail_url)}
                  alt={t("history.thumbnailAlt")}
                  className="h-24 w-24 shrink-0 rounded-xl bg-brand-50 object-cover"
                />
                <div className="min-w-0 flex-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <h2 className="font-bold text-brand-900">
                      {item.crop} · {item.disease}
                    </h2>
                    <SeverityBadge level={item.severity_level} label={t(`severity.${item.severity_level}`, item.severity_level)} />
                    {item.uncertain && (
                      <span className="badge bg-amber-100 text-amber-800">{t("common.uncertain")}</span>
                    )}
                  </div>
                  <p className="mt-1 text-sm text-slate-500">
                    {t("common.confidence")}: {Math.round(item.confidence * 100)}%
                  </p>
                  <p className="mt-1 flex items-center gap-1 text-xs text-slate-400">
                    <ClockIcon className="h-3.5 w-3.5" /> {new Date(item.created_at).toLocaleString()}
                  </p>
                </div>
                <button
                  type="button"
                  className="btn-secondary shrink-0 self-start !px-3 !py-2 text-red-700 sm:self-center"
                  onClick={() => onDelete(item.id)}
                  disabled={deletingId === item.id}
                  aria-label={`${t("history.delete")}: ${item.crop} ${item.disease}`}
                >
                  <TrashIcon className="h-4 w-4" /> {t("history.delete")}
                </button>
              </li>
            ))}
          </ul>
          {data.total > data.items.length && (
            <div className="mt-5 text-center">
              <button type="button" className="btn-secondary" onClick={() => setLimit((value) => value + PAGE_SIZE)}>
                {t("history.loadMore")}
              </button>
            </div>
          )}
        </>
      )}
    </div>
  );
}
