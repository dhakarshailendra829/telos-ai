# Architecture

## Overview

Telos AI is a distributed multi-agent platform composed of three layers:

1. **Ingestion & Orchestration** (FastAPI + LangGraph) — receives alerts, runs the
   agent workflow, persists results.
2. **Knowledge Layer** (ChromaDB + graph backend) — retrieval-augmented context for
   agents: past incidents, runbooks, and the live service-dependency graph.
3. **Presentation Layer** (React) — dashboards, chat, graph visualization, simulation
   comparison, and reports.

## Agent Workflow (LangGraph)

```
alerts --> Correlator --> Root-Cause --> Impact --> Graph Analysis --> Simulator --> Reporter --> incident record
```

- **Correlator Agent** — groups related raw alerts into one incident.
- **Root-Cause Agent** — LLM + RAG hypothesis with cited evidence and confidence score.
- **Impact Agent** — estimates affected users/services and revenue-at-risk using the
  dependency graph.
- **Graph Agent** — summarizes the cascade/failure-propagation path.
- **Simulator Agent** — proposes 2-4 remediation strategies with risk/time trade-offs.
- **Reporter Agent** — compiles the final Markdown postmortem.
- **Learner Agent** — runs asynchronously on feedback submission; updates the vector
  store with corrected summaries for future retrieval.

Each node reads/writes a shared `IncidentState` TypedDict (see `backend/app/agents/state.py`),
so agents remain independently testable while sharing context.

## Data Model

- `Alert` — raw monitoring event, linked to an `Incident`.
- `Incident` — correlated group of alerts with root cause, impact, evidence, postmortem.
- `RemediationOption` — one simulated fix strategy per incident.
- `Feedback` — engineer correction/confirmation used for continuous learning.

## Knowledge Graph

Default backend is in-process NetworkX (`GRAPH_BACKEND=networkx`) — zero infra, good for
demos and small topologies. Switch to Neo4j (`GRAPH_BACKEND=neo4j`) for large-scale,
persistent, queryable topologies via `docker-compose --profile graph-neo4j up`.

## RAG

ChromaDB stores two document types, distinguished via `metadata.type`:
- `runbook` — operational documentation
- `incident_summary` — past resolved incidents, indexed by the Learner Agent

## Extensibility

- Swap `LLM_PROVIDER` in `.env` and update `app/agents/llm_client.py` to support
  OpenAI or a local model server.
- Add new agents by writing a node function `(IncidentState) -> IncidentState` and
  wiring it into `app/agents/orchestrator.py`.
