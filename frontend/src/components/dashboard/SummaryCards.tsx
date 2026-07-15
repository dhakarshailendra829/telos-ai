import { DashboardSummary } from "../../lib/api";

interface Props {
  summary: DashboardSummary;
}

const cardConfig = [
  { key: "open_incidents", label: "Open Incidents", accent: "border-indigo-500", text: "text-indigo-400" },
  { key: "critical_incidents", label: "Critical", accent: "border-red-500", text: "text-red-400" },
  { key: "total_affected_users", label: "Affected Users", accent: "border-amber-500", text: "text-amber-400", format: true },
  { key: "avg_mttr_minutes", label: "Avg MTTR (min)", accent: "border-emerald-500", text: "text-emerald-400" },
  { key: "incidents_last_24h", label: "Last 24h", accent: "border-sky-500", text: "text-sky-400" },
] as const;

export default function SummaryCards({ summary }: Props) {
  return (
    <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
      {cardConfig.map((c) => {
        const raw = summary[c.key];
        const value = "format" in c && c.format ? raw.toLocaleString() : raw;
        return (
          <div
            key={c.key}
            className={`rounded-xl border-l-4 ${c.accent} border-t border-r border-b border-slate-800 bg-slate-900/60 p-4 shadow-sm hover:shadow-md transition-shadow`}
          >
            <p className="text-xs text-slate-400 uppercase tracking-wide">{c.label}</p>
            <p className={`text-2xl font-semibold mt-1 ${c.text}`}>{value}</p>
          </div>
        );
      })}
    </div>
  );
}
