import { useEffect, useState } from "react";
import { fetchGraph, GraphData } from "../lib/api";
import DependencyGraph from "../components/graph/DependencyGraph";

export default function GraphPage() {
  const [data, setData] = useState<GraphData | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchGraph()
      .then(setData)
      .catch(() => setError("Could not load the service graph."));
  }, []);

  return (
    <div className="max-w-6xl mx-auto space-y-4">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">Service Dependency Graph</h1>
        <p className="text-sm text-slate-500 mt-1">
          Live topology of your telecom stack — used by the Impact and Graph Agents to trace cascading failures.
        </p>
      </div>

      {error && (
        <div className="rounded-xl border border-red-500/30 bg-red-500/5 p-4 text-sm text-red-400">
          {error}
        </div>
      )}

      {!error && !data && (
        <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-8 text-center">
          <p className="text-slate-400 text-sm">Loading graph...</p>
        </div>
      )}

      {data && data.nodes.length === 0 && (
        <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-8 text-center">
          <p className="text-slate-400 text-sm">
            No services in the graph yet. Run <code className="text-indigo-400">python scripts/seed_graph.py</code> to seed a demo topology.
          </p>
        </div>
      )}

      {data && data.nodes.length > 0 && <DependencyGraph data={data} />}
    </div>
  );
}
