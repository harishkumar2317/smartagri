import { AlertIcon, InfoIcon, Spinner } from "./Icons";

/** Loading placeholder with an accessible status role. */
export function LoadingState({ message = "Loading…" }) {
  return (
    <div role="status" className="flex items-center justify-center gap-3 rounded-2xl bg-white p-10 text-slate-500 shadow-card">
      <Spinner />
      <span>{message}</span>
    </div>
  );
}

/** Error panel with an optional retry button. */
export function ErrorState({ message, onRetry, retryLabel = "Retry" }) {
  return (
    <div role="alert" className="rounded-2xl border border-red-200 bg-red-50 p-6 text-red-800">
      <p className="flex items-center gap-2 font-semibold">
        <AlertIcon /> {message}
      </p>
      {onRetry && (
        <button type="button" className="btn-secondary mt-4" onClick={onRetry}>
          {retryLabel}
        </button>
      )}
    </div>
  );
}

/** Empty-state panel. */
export function EmptyState({ title, hint, action }) {
  return (
    <div className="flex flex-col items-center gap-2 rounded-2xl border border-dashed border-brand-200 bg-white p-12 text-center">
      <span className="mb-1 flex h-12 w-12 items-center justify-center rounded-full bg-brand-100 text-brand-700">
        <InfoIcon className="h-6 w-6" />
      </span>
      <h3 className="text-lg font-semibold text-brand-900">{title}</h3>
      {hint && <p className="max-w-md text-sm text-slate-500">{hint}</p>}
      {action}
    </div>
  );
}
