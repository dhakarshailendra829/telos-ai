import { useMemo } from "react";
import ReactFlow, { Background, Controls, Edge, Node, MarkerType } from "reactflow";
import "reactflow/dist/style.css";
import { GraphData } from "../../lib/api";

const KIND_STYLES: Record<string, { bg: string; border: string; icon: string }> = {
  service: { bg: "#1e1b4b", border: "#6366f1", icon: "⚙" },
  database: { bg: "#1e293b", border: "#0ea5e9", icon: "🗄" },
  cache: { bg: "#3b0764", border: "#a855f7", icon: "⚡" },
  external: { bg: "#052e2b", border: "#10b981", icon: "🌐" },
};

interface Props {
  data: GraphData;
}

export default function DependencyGraph({ data }: Props) {
  const nodes: Node[] = useMemo(
    () =>
      data.nodes.map((n, idx) => {
        const kind = n.kind ?? "service";
        const style = KIND_STYLES[kind] ?? KIND_STYLES.service;
        const cols = Math.min(4, Math.ceil(Math.sqrt(data.nodes.length)));
        return {
          id: n.id,
          data: { label: `${style.icon}  ${n.id}` },
          position: { x: (idx % cols) * 200, y: Math.floor(idx / cols) * 130 },
          style: {
            background: style.bg,
            color: "#f1f5f9",
            border: `1.5px solid ${style.border}`,
            borderRadius: 10,
            fontSize: 12,
            fontWeight: 500,
            padding: "10px 14px",
            boxShadow: `0 0 12px -2px ${style.border}55`,
          },
        };
      }),
    [data.nodes]
  );

  const edges: Edge[] = useMemo(
    () =>
      data.edges.map((e, idx) => ({
        id: `e${idx}`,
        source: e.source,
        target: e.target,
        animated: true,
        style: { stroke: "#6366f1", strokeWidth: 1.5 },
        markerEnd: { type: MarkerType.ArrowClosed, color: "#6366f1" },
      })),
    [data.edges]
  );

  const kindsPresent = useMemo(
    () => Array.from(new Set(data.nodes.map((n) => n.kind ?? "service"))),
    [data.nodes]
  );

  return (
    <div className="space-y-3">
      <div className="flex gap-4 text-xs text-slate-400">
        {kindsPresent.map((kind) => (
          <div key={kind} className="flex items-center gap-1.5">
            <span
              className="h-2.5 w-2.5 rounded-full"
              style={{ background: KIND_STYLES[kind]?.border ?? "#6366f1" }}
            />
            <span className="capitalize">{kind}</span>
          </div>
        ))}
      </div>
      <div style={{ height: "65vh" }} className="rounded-xl border border-slate-800 bg-slate-950 overflow-hidden">
        <ReactFlow nodes={nodes} edges={edges} fitView proOptions={{ hideAttribution: true }}>
          <Background color="#1e293b" gap={18} />
          <Controls className="!bg-slate-900 !border-slate-700" />
        </ReactFlow>
      </div>
    </div>
  );
}
