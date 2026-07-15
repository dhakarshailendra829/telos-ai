import { useParams, Link } from "react-router-dom";
import { useIncident } from "../hooks/useIncident";
import EvidencePanel from "../components/incident/EvidencePanel";
import ImpactSummary from "../components/incident/ImpactSummary";
import RemediationTable from "../components/simulation/RemediationTable";
import FeedbackForm from "../components/feedback/FeedbackForm";

const severityStyles: Record<string, string> = {
  low: "bg-emerald-500/15 text-emerald-400 border-emerald-500/30",
  medium: "bg-amber-500/15 text-amber-400 border-amber-500/30",
  high: "bg-orange-500/15 text-orange-400 border-orange-500/30",
  critical: "bg-red-500/15 text-red-400 border-red-500/30",
};

export default function IncidentDetailPage() {
  const { id } = useParams();
  const incidentId = Number(id);
  const { incident, loading } = useIncident(incidentId);

  if (loading) {
    return <p className="text-slate-400 text-sm max-w-4xl mx-auto">Loading...</p>;
  }
  if (!incident) {
    return <p className="text-slate-400 text-sm max-w-4xl mx-auto">Incident not found.</p>;
  }

  return (
    <div className="space-y-6 max-w-4xl mx-auto">
      <Link to="/" className="text-xs text-slate-500 hover:text-slate-300">
        ← Back to dashboard
      </Link>

      <div>
        <div className="flex items-center gap-3 mb-2">
          <span
            className={`text-[10px] font-semibold uppercase px-2 py-0.5 rounded-full border ${severityStyles[incident.severity]}`}
          >
            {incident.severity}
          </span>
          <span className="text-xs text-slate-500 capitalize">{incident.status}</span>
        </div>
        <h1 className="text-2xl font-semibold tracking-tight">{incident.title}</h1>
        <p className="text-sm text-slate-400 mt-1">{incident.root_cause}</p>
      </div>

      <ImpactSummary incident={incident} />
      <EvidencePanel evidence={incident.evidence} confidence={incident.confidence} />

      <div>
        <h2 className="text-sm font-medium text-slate-300 mb-2">Remediation Options</h2>
        <RemediationTable options={incident.remediation_options} />
      </div>

      {incident.postmortem && (
        <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-5">
          <h2 className="text-sm font-medium text-slate-300 mb-3">Postmortem</h2>
          <div className="prose prose-invert prose-sm max-w-none whitespace-pre-wrap text-slate-300">
            {incident.postmortem}
          </div>
        </div>
      )}

      <FeedbackForm incidentId={incident.id} />
    </div>
  );
}
