const STYLES = {
  healthy: "bg-brand-100 text-brand-800",
  low: "bg-emerald-100 text-emerald-800",
  moderate: "bg-amber-100 text-amber-800",
  high: "bg-orange-100 text-orange-800",
  critical: "bg-red-100 text-red-800",
  unknown: "bg-slate-100 text-slate-600",
};

/** Coloured pill for a severity level. */
export default function SeverityBadge({ level = "unknown", label }) {
  const style = STYLES[level] || STYLES.unknown;
  return <span className={`badge ${style}`}>{label || level}</span>;
}
