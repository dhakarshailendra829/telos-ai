# Telos AI — Autonomous Telecom Reliability Orchestrator

> An AI-driven multi-agent platform that predicts, diagnoses, simulates, and resolves telecom service incidents before they impact customers.

## What it does

Telos AI turns a flood of alerts into a managed, explainable incident-resolution workflow:

1. **Ingest** alerts/logs from monitoring systems (Prometheus/Grafana, file upload, API).
2. **Correlate** related alerts into a single incident (Correlator Agent).
3. **Diagnose** root cause using LLM + RAG over runbooks and past incidents (Root-Cause Agent).
4. **Estimate business impact** — affected users, SLA risk, severity (Impact Agent).
5. **Simulate recovery options** — e.g. Restart Pods vs Rollback Deployment vs Restart DB, each with risk/time trade-offs (Simulator Agent).
6. **Visualize** the service dependency knowledge graph to show cascading failure paths (Graph Agent).
7. **Report** — auto-generated postmortem with timeline, root cause, actions, lessons learned (Reporter Agent).
8. **Learn** — incorporates engineer feedback/corrections to improve future diagnoses (Learner Agent).

## Stack

- **Backend:** FastAPI, LangGraph (multi-agent orchestration), SQLModel + PostgreSQL/SQLite, ChromaDB (RAG), Neo4j or NetworkX (knowledge graph)
- **Frontend:** React + Vite + TypeScript, React Flow (graph viz), Recharts (dashboards), TailwindCSS
- **Infra:** Docker Compose (backend, frontend, Postgres, Chroma, Neo4j)

## Quick start

```bash
cp .env.example .env
# fill in your LLM API key(s) in .env
docker-compose up --build
```

- Backend API: http://localhost:8000/docs
- Frontend: http://localhost:5173

## Project layout

See `docs/ARCHITECTURE.md` for the full design and `docs/ROADMAP.md` for the build plan.

## Seeding demo data

```bash
python scripts/generate_incidents.py   # synthetic alerts/incidents
python scripts/seed_graph.py           # seed service-dependency graph
```

## Evaluation

```bash
python scripts/evaluate.py
```
Reports diagnosis accuracy vs ground truth, and simulated MTTR reduction. See `docs/EVALUATION.md`.
