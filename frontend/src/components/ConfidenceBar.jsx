/**
 * Accessible confidence bar with an optional decision-threshold marker.
 *
 * @param {object} props
 * @param {number} props.value confidence in [0, 1]
 * @param {number} [props.threshold] optional threshold marker
 * @param {string} [props.label] visible label
 * @param {boolean} [props.showPercent] show the percentage on the right
 */
export default function ConfidenceBar({ value = 0, threshold, label, showPercent = true }) {
  const clamped = Math.max(0, Math.min(1, Number(value) || 0));
  const pct = Math.round(clamped * 100);
  const low = threshold !== undefined && clamped < threshold;
  return (
    <div>
      {(label || showPercent) && (
        <div className="mb-1 flex items-center justify-between gap-2 text-sm">
          <span className="text-slate-600">{label}</span>
          <span className={`font-semibold ${low ? "text-amber-700" : "text-brand-800"}`}>{pct}%</span>
        </div>
      )}
      <div
        className="relative h-2.5 w-full overflow-hidden rounded-full bg-brand-100"
        role="progressbar"
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={pct}
        aria-label={label || "Confidence"}
      >
        <div
          className={`h-full rounded-full transition-all ${low ? "bg-amber-500" : "bg-brand-600"}`}
          style={{ width: `${pct}%` }}
        />
        {threshold !== undefined && (
          <span
            className="absolute top-0 h-full w-0.5 bg-slate-600/70"
            style={{ left: `${Math.round(threshold * 100)}%` }}
            title={`Threshold ${Math.round(threshold * 100)}%`}
          />
        )}
      </div>
    </div>
  );
}
