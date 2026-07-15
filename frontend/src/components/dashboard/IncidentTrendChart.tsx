import { useMemo } from "react";
import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import { Incident } from "../../lib/api";

interface Props {
  incidents: Incident[];
}

function bucketByDay(incidents: Incident[]) {
  const buckets: Record<string, number> = {};
  incidents.forEach((i) => {
    const day = new Date(i.created_at).toLocaleDateString("en-US", { month: "short", day: "numeric" });
    buckets[day] = (buckets[day] ?? 0) + 1;
  });
  return Object.entries(buckets)
    .map(([day, count]) => ({ day, count }))
    .slice(-14);
}

export default function IncidentTrendChart({ incidents }: Props) {
  const data = useMemo(() => bucketByDay(incidents), [incidents]);

  if (data.length === 0) {
    return (
      <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 h-64 flex items-center justify-center">
        <p className="text-sm text-slate-500">No trend data yet</p>
      </div>
    );
  }

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
      <h3 className="text-sm font-medium text-slate-300 mb-2">Incidents Over Time</h3>
      <ResponsiveContainer width="100%" height={220}>
        <AreaChart data={data}>
          <defs>
            <linearGradient id="incidentGradient" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#6366f1" stopOpacity={0.5} />
              <stop offset="95%" stopColor="#6366f1" stopOpacity={0} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" vertical={false} />
          <XAxis dataKey="day" stroke="#64748b" fontSize={11} tickLine={false} axisLine={false} />
          <YAxis stroke="#64748b" fontSize={11} tickLine={false} axisLine={false} allowDecimals={false} />
          <Tooltip
            contentStyle={{ background: "#0f172a", border: "1px solid #334155", borderRadius: 8 }}
            labelStyle={{ color: "#e2e8f0" }}
          />
          <Area type="monotone" dataKey="count" stroke="#6366f1" strokeWidth={2} fill="url(#incidentGradient)" />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
