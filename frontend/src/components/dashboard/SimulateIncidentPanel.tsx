import { useState } from "react";
import { ingestAlerts, AlertInput } from "../../lib/api";

const SCENARIOS: { label: string; alerts: AlertInput[] }[] = [
  {
    label: "Simulate Redis Outage",
    alerts: [
      { source: "Prometheus", service: "redis", message: "Redis connection pool exhausted", raw_payload: {}, severity: "high" },
      { source: "Datadog", service: "payment-api", message: "Payment API 5xx error rate spike", raw_payload: {}, severity: "critical" },
    ],
  },
  {
    label: "Simulate Billing DB Slowdown",
    alerts: [
      { source: "Zabbix", service: "billing-db", message: "Query latency p99 exceeds 5 seconds", raw_payload: {}, severity: "medium" },
      { source: "Prometheus", service: "recharge-api", message: "Recharge API request queue backing up", raw_payload: {}, severity: "high" },
    ],
  },
];

interface Props {
  onCreated?: () => void;
}

export default function SimulateIncidentPanel({ onCreated }: Props) {
  const [loadingIndex, setLoadingIndex] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleClick = async (index: number) => {
    setLoadingIndex(index);
    setError(null);
    try {
      await ingestAlerts(SCENARIOS[index].alerts);
      onCreated?.();
    } catch (err) {
      setError("Failed to ingest alerts. Check the backend is running and reachable.");
    } finally {
      setLoadingIndex(null);
    }
  };

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
      <div className="flex items-center justify-between mb-3">
        <h3 className="text-sm font-medium text-slate-300">Try it out</h3>
        <span className="text-xs text-slate-500">No setup needed — sends demo alerts to the backend</span>
      </div>
      <div className="flex flex-wrap gap-2">
        {SCENARIOS.map((scenario, index) => (
          <button
            key={scenario.label}
            onClick={() => handleClick(index)}
            disabled={loadingIndex !== null}
            className="text-sm px-4 py-2 rounded-md bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {loadingIndex === index ? "Running agents..." : scenario.label}
          </button>
        ))}
      </div>
      {error && <p className="text-xs text-red-400 mt-2">{error}</p>}
    </div>
  );
}
