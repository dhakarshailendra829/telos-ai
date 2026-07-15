import { Incident } from "../../lib/api";

interface Props {
  incident: Incident;
}

export default function ImpactSummary({ incident }: Props) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-5 grid grid-cols-3 gap-6">
      <div>
        <p className="text-xs text-slate-500 uppercase tracking-wide">Affected Users</p>
        <p className="text-xl font-semibold text-amber-400 mt-1">
          {incident.affected_users?.toLocaleString() ?? "—"}
        </p>
      </div>
      <div>
        <p className="text-xs text-slate-500 uppercase tracking-wide">Revenue at Risk</p>
        <p className="text-xl font-semibold text-red-400 mt-1">
          {incident.estimated_revenue_at_risk != null
            ? `$${incident.estimated_revenue_at_risk.toLocaleString()}`
            : "—"}
        </p>
      </div>
      <div>
        <p className="text-xs text-slate-500 uppercase tracking-wide">Affected Services</p>
        <p className="text-sm text-slate-200 mt-1.5">{incident.affected_services.join(", ") || "—"}</p>
      </div>
    </div>
  );
}
