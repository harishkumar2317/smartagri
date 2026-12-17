import ConfidenceBar from "./ConfidenceBar";

/**
 * Ranked top-k predictions with bars.
 *
 * @param {object} props
 * @param {Array<{class_id: string, crop: string, disease: string, confidence: number}>} props.items
 * @param {number} [props.threshold]
 * @param {(item: object) => string} [props.renderName] optional localised name
 */
export default function TopPredictions({ items = [], threshold, renderName }) {
  return (
    <ol className="space-y-3">
      {items.map((item, index) => (
        <li key={item.class_id}>
          <div className="mb-1 flex items-baseline justify-between gap-3 text-sm">
            <span className="truncate font-medium text-slate-700">
              <span className="mr-1.5 text-slate-400">#{index + 1}</span>
              {renderName ? renderName(item) : `${item.crop} · ${item.disease}`}
            </span>
            <span className="shrink-0 font-semibold text-slate-600">{Math.round(item.confidence * 100)}%</span>
          </div>
          <ConfidenceBar value={item.confidence} threshold={threshold} showPercent={false} />
        </li>
      ))}
    </ol>
  );
}
