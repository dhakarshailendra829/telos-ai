import { useEffect, useState, useCallback } from "react";
import { fetchIncidents, fetchDashboardSummary, DashboardSummary, Incident } from "../lib/api";
import SummaryCards from "../components/dashboard/SummaryCards";
import IncidentList from "../components/dashboard/IncidentList";
import SeverityBreakdownChart from "../components/dashboard/SeverityBreakdownChart";
import IncidentTrendChart from "../components/dashboard/IncidentTrendChart";
import SimulateIncidentPanel from "../components/dashboard/SimulateIncidentPanel";

export default function DashboardPage() {
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [loading, setLoading] = useState(true);

  const refresh = useCallback(() => {
    setLoading(true);
    Promise.all([fetchIncidents(), fetchDashboardSummary()])
      .then(([incidentsData, summaryData]) => {
        setIncidents(incidentsData);
        setSummary(summaryData);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  return (
    <div className="space-y-6 max-w-6xl mx-auto">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">Incident Dashboard</h1>
        <p className="text-sm text-slate-500 mt-1">
          Real-time overview of telecom service reliability across your stack.
        </p>
      </div>

      <SimulateIncidentPanel onCreated={refresh} />

      {summary && <SummaryCards summary={summary} />}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <IncidentTrendChart incidents={incidents} />
        <SeverityBreakdownChart incidents={incidents} />
      </div>

      <div>
        <h2 className="text-sm font-medium text-slate-300 mb-2">Active Incidents</h2>
        {loading ? (
          <p className="text-slate-400 text-sm">Loading incidents...</p>
        ) : (
          <IncidentList incidents={incidents} />
        )}
      </div>
    </div>
  );
}
