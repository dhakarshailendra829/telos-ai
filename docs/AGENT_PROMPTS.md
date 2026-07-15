# Agent System Prompts

This document is the single source of truth for every agent's system prompt.
When you change a prompt in code, update it here too.

## Correlator Agent
Location: `backend/app/agents/correlator_agent.py`

Groups raw alerts into one incident using shared services, timing proximity, and
plausible causal chains. Outputs `{title, grouped_alert_ids, reasoning}`.

## Root-Cause Agent
Location: `backend/app/agents/root_cause_agent.py`

Hypothesizes root cause using correlated alerts + RAG context (similar past incidents,
runbook excerpts). Outputs `{root_cause, confidence, evidence[]}`.

## Impact Agent
Location: `backend/app/agents/impact_agent.py`

Estimates affected users, services, revenue-at-risk, and severity using the
root cause and the service graph's cascade. Outputs
`{affected_users, affected_services[], estimated_revenue_at_risk, severity}`.

## Graph Agent
Location: `backend/app/agents/graph_agent.py`

Summarizes the failure propagation path as a one-sentence chain
(e.g. "Redis -> Auth -> Payment -> Recharge -> Customers").

## Simulator Agent
Location: `backend/app/agents/simulator_agent.py`

Proposes 2-4 remediation strategies with risk/time trade-offs, recommending one.
Outputs `{options: [{strategy, description, risk, estimated_recovery_minutes, recommended}]}`.

## Reporter Agent
Location: `backend/app/agents/reporter_agent.py`

Compiles a Markdown postmortem (timeline, root cause, impact, remediation, lessons
learned) under 400 words.

## Learner Agent
Location: `backend/app/agents/learner_agent.py`

Not LLM-driven — applies engineer feedback to the incident state and re-indexes a
corrected summary into the vector store for future retrieval.
