# Evaluation Plan

## 1. Diagnosis Accuracy
Run `scripts/evaluate.py` against a labeled test set of incidents (`data/eval_incidents.json`).
Metric: % of incidents where `root_cause` matches ground truth (exact or LLM-graded semantic match).
Target: ~90-95%, consistent with published RAG-enhanced telecom classification results.

## 2. Time-to-Resolution (MTTR)
Compare wall-clock time from alert ingestion to proposed fix (`Reporter Agent` completion)
against a manual-triage baseline. Target: 1-2 minutes per incident investigation.

## 3. User Feedback
Collected via `/api/v1/incidents/{id}/feedback`. Track `was_diagnosis_correct` rate over time
as a proxy for agent quality drift and continuous-learning effectiveness.

## 4. Scalability
Load-test `/api/v1/incidents/ingest` with increasing alert batch sizes and concurrent incidents;
track p95 latency and LLM token cost per incident.
