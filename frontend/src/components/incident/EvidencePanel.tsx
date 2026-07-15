import { Evidence } from "../../lib/api";

interface Props {
  evidence: Evidence[];
  confidence?: number;
}

function confidenceColor(c: number) {
  if (c >= 0.8) return "text-emerald-400";
  if (c >= 0.5) return "text-amber-400";
  return "text-red-400";
}

export default function EvidencePanel({ evidence, confidence }: Props) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-5">
      <div className="flex items-center justify-between mb-3">
        <h3 className="text-sm font-medium text-slate-300">Evidence</h3>
        {confidence != null && (
          <span className={`text-xs font-medium ${confidenceColor(confidence)}`}>
            Confidence: {(confidence * 100).toFixed(0)}%
          </span>
        )}
      </div>
      {evidence.length === 0 ? (
        <p className="text-sm text-slate-500">No evidence recorded.</p>
      ) : (
        <ul className="space-y-3">
          {evidence.map((e, idx) => (
            <li key={idx} className="border-l-2 border-indigo-500/40 pl-3">
              <span className="text-slate-500 text-xs uppercase tracking-wide">{e.source}</span>
              <p className="text-sm text-slate-200 mt-0.5">{e.snippet}</p>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
