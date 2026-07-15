import clsx from "clsx";
import { RemediationOption } from "../../lib/api";

const riskConfig: Record<string, { color: string; width: string; label: string }> = {
  low: { color: "bg-emerald-500", width: "w-1/3", label: "text-emerald-400" },
  medium: { color: "bg-amber-500", width: "w-2/3", label: "text-amber-400" },
  high: { color: "bg-red-500", width: "w-full", label: "text-red-400" },
};

interface Props {
  options: RemediationOption[];
  onSelect?: (id: number) => void;
}

export default function RemediationTable({ options, onSelect }: Props) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 overflow-hidden">
      <table className="w-full text-sm">
        <thead className="bg-slate-900 text-slate-500 text-xs uppercase tracking-wide">
          <tr>
            <th className="text-left px-4 py-2.5">Strategy</th>
            <th className="text-left px-4 py-2.5">Risk</th>
            <th className="text-left px-4 py-2.5">Recovery</th>
            <th className="text-left px-4 py-2.5" />
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-800">
          {options.map((opt) => {
            const risk = riskConfig[opt.risk] ?? riskConfig.medium;
            return (
              <tr key={opt.id} className={clsx(opt.recommended && "bg-indigo-500/5")}>
                <td className="px-4 py-3">
                  <div className="flex items-center gap-2">
                    <span className="font-medium text-slate-100">{opt.strategy}</span>
                    {opt.recommended && (
                      <span className="text-[10px] font-semibold uppercase px-1.5 py-0.5 rounded-full bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
                        Recommended
                      </span>
                    )}
                  </div>
                  <p className="text-xs text-slate-500 mt-0.5">{opt.description}</p>
                </td>
                <td className="px-4 py-3">
                  <div className="flex items-center gap-2">
                    <div className="h-1.5 w-16 rounded-full bg-slate-800 overflow-hidden">
                      <div className={clsx("h-full rounded-full", risk.color, risk.width)} />
                    </div>
                    <span className={clsx("text-xs capitalize font-medium", risk.label)}>{opt.risk}</span>
                  </div>
                </td>
                <td className="px-4 py-3 text-slate-300">{opt.estimated_recovery_minutes} min</td>
                <td className="px-4 py-3">
                  {onSelect && (
                    <button
                      onClick={() => onSelect(opt.id)}
                      className="text-xs px-3 py-1.5 rounded-md border border-slate-700 hover:bg-slate-800 hover:border-slate-600 transition-colors"
                    >
                      Select
                    </button>
                  )}
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
