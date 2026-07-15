# Implementation Roadmap

## Phase 1 — Data & Backend Setup
- [x] Project scaffolding (this repo)
- [ ] Generate synthetic incidents (`scripts/generate_incidents.py`)
- [ ] Verify DB schema via `init_db()` / Alembic migration baseline

## Phase 2 — Core Agents
- [x] Correlator Agent
- [x] Root-Cause Agent
- [x] Knowledge search via `app/rag/retriever.py`

## Phase 3 — Analysis & Recommendation
- [x] Impact Agent
- [x] Simulator Agent
- [x] Evidence + confidence scoring in Root-Cause Agent output

## Phase 4 — Frontend & Integration
- [ ] Incident dashboard (list + severity/impact cards)
- [ ] Chat/Q&A view backed by `/api/v1/incidents/{id}`
- [ ] Slack notifications via `app/tools/slack_notifier.py`

## Phase 5 — Knowledge Graph & Learning
- [x] NetworkX graph backend (default)
- [ ] Neo4j backend validation at scale
- [x] Feedback loop -> Learner Agent -> vector store re-indexing

## Phase 6 — Evaluation
- [ ] Diagnosis accuracy vs ground truth (`scripts/evaluate.py`)
- [ ] MTTR comparison vs manual baseline
- [ ] Scalability test under increasing incident/log volume
