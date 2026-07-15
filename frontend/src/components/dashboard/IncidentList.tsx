import { Link } from "react-router-dom";
import clsx from "clsx";
import { Incident } from "../../lib/api";

const severityStyles: Record<string, string> = {
  low: "bg-emerald-500/15 text-emerald-400 border-emerald-500/30",
  medium: "bg-amber-500/15 text-amber-400 border-amber-500/30",
  high: "bg-orange-500/15 text-orange-400 border-orange-500/30",
  critical: "bg-red-500/15 text-red-400 border-red-500/30",
};

const statusStyles: Record<string, string> = {
  open: "text-slate-400",
  investigating: "text-indigo-400",
  simulating: "text-purple-400",
  resolved: "text-emerald-400",
  closed: "text-slate-500",
};

interface Props {
  incidents: Incident[];
}

export default function IncidentList({ incidents }: Props) {
  if (incidents.length === 0) {
    return (
      <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-8 text-center">
        <p className="text-slate-400 text-sm">No incidents yet. Ingest alerts to get started.</p>
      </div>
    );
  }

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 divide-y divide-slate-800 overflow-hidden">
      {incidents.map((incident) => (
        <Link
          key={incident.id}
          to={`/incidents/${incident.id}`}
          className="flex items-center justify-between px-4 py-3 hover:bg-slate-800/50 transition-colors group"
        >
          <div className="flex items-center gap-3 min-w-0">
            <span
              className={clsx(
                "text-[10px] font-semibold uppercase px-2 py-0.5 rounded-full border shrink-0",
                severityStyles[incident.severity]
              )}
            >
              {incident.severity}
            </span>
            <div className="min-w-0">
              <p className="text-sm font-medium text-slate-100 group-hover:text-white truncate">
                {incident.title}
              </p>
              <p className="text-xs text-slate-500 truncate">{incident.root_cause ?? "Investigating..."}</p>
            </div>
          </div>
          <div className="text-right shrink-0 ml-4">
            <p className={clsx("text-xs font-medium capitalize", statusStyles[incident.status])}>
              {incident.status}
            </p>
            {incident.affected_users != null && (
              <p className="text-xs text-slate-500">{incident.affected_users.toLocaleString()} users</p>
            )}
          </div>
        </Link>
      ))}
    </div>
  );
}
