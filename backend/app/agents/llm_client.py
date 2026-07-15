"""
Provider-agnostic LLM client.

Switch providers with LLM_PROVIDER in .env: gemini | openai | grok | mock
No other code changes needed anywhere else in the project when you switch.

LLM_PROVIDER=mock returns realistic canned JSON that now varies based on
the services mentioned in the input alerts, so different demo scenarios
(Redis vs billing-db, etc.) produce visibly different incidents. Use this
whenever you want to test the full pipeline and UI with zero API calls.
"""
import json
import random
import re
from app.core.config import settings


def complete(system_prompt: str, user_prompt: str, max_tokens: int = 3000) -> str:
    provider = settings.LLM_PROVIDER.lower()

    if provider == "mock":
        return _mock_complete(system_prompt, user_prompt)

    if provider == "gemini":
        return _gemini_complete(system_prompt, user_prompt, max_tokens)

    if provider == "openai":
        return _openai_complete(system_prompt, user_prompt, max_tokens)

    if provider == "grok":
        return _grok_complete(system_prompt, user_prompt, max_tokens)

    raise ValueError(f"Unsupported LLM_PROVIDER: {provider}")


def _gemini_complete(system_prompt: str, user_prompt: str, max_tokens: int) -> str:
    import google.generativeai as genai

    genai.configure(api_key=settings.GEMINI_API_KEY)
    model = genai.GenerativeModel(model_name=settings.LLM_MODEL, system_instruction=system_prompt)
    response = model.generate_content(user_prompt, generation_config={"max_output_tokens": max_tokens})
    return response.text


def _openai_complete(system_prompt: str, user_prompt: str, max_tokens: int) -> str:
    from openai import OpenAI

    client = OpenAI(api_key=settings.OPENAI_API_KEY)
    response = client.chat.completions.create(
        model=settings.LLM_MODEL,
        max_tokens=max_tokens,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    return response.choices[0].message.content


def _grok_complete(system_prompt: str, user_prompt: str, max_tokens: int) -> str:
    from openai import OpenAI

    client = OpenAI(api_key=settings.GROK_API_KEY, base_url="https://api.x.ai/v1")
    response = client.chat.completions.create(
        model=settings.LLM_MODEL,
        max_tokens=max_tokens,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    return response.choices[0].message.content


# --- Mock scenarios, keyed by a service name that appears in the alert payload ---

_SCENARIOS = {
    "redis": {
        "title": "Redis Failure Cascading to Payment API",
        "root_cause": "Redis connection pool exhaustion caused cascading auth and payment failures.",
        "services": ["redis", "auth-service", "payment-api"],
        "cascade": "redis -> auth-service -> payment-api -> customer-portal",
        "evidence": [
            {"source": "logs", "snippet": "Redis connection pool exhausted at 14:02:03 UTC", "relevance": 0.95},
            {"source": "runbook:redis-failover.md", "snippet": "Pool exhaustion typically follows a spike in concurrent auth checks", "relevance": 0.8},
        ],
        "options": [
            {"strategy": "Restart Pods", "description": "Restart affected Redis and auth pods.", "risk": "low", "estimated_recovery_minutes": 2, "recommended": True},
            {"strategy": "Rollback Deployment", "description": "Roll back to last known-good release.", "risk": "medium", "estimated_recovery_minutes": 8, "recommended": False},
            {"strategy": "Restart Database", "description": "Full Redis cluster restart.", "risk": "high", "estimated_recovery_minutes": 20, "recommended": False},
        ],
    },
    "billing-db": {
        "title": "Billing Database Slow Queries Impacting Recharge API",
        "root_cause": "Billing database query latency spiked due to an unoptimized query plan, backing up the recharge request queue.",
        "services": ["billing-db", "recharge-api"],
        "cascade": "billing-db -> recharge-api -> customer-portal",
        "evidence": [
            {"source": "logs", "snippet": "Query latency p99 exceeded 5s at 09:12:41 UTC", "relevance": 0.92},
            {"source": "runbook:db-performance.md", "snippet": "Missing index on recharge_transactions.user_id was flagged in last review", "relevance": 0.75},
        ],
        "options": [
            {"strategy": "Add Missing Index", "description": "Apply the pending index migration on recharge_transactions.", "risk": "low", "estimated_recovery_minutes": 5, "recommended": True},
            {"strategy": "Scale Read Replica", "description": "Route recharge reads to a scaled replica.", "risk": "medium", "estimated_recovery_minutes": 12, "recommended": False},
            {"strategy": "Restart Database", "description": "Full billing-db restart to clear query cache.", "risk": "high", "estimated_recovery_minutes": 15, "recommended": False},
        ],
    },
}

_DEFAULT_SCENARIO = _SCENARIOS["redis"]


def _pick_scenario(user_prompt: str) -> dict:
    for key, scenario in _SCENARIOS.items():
        if key in user_prompt.lower():
            return scenario
    return _DEFAULT_SCENARIO


def _mock_complete(system_prompt: str, user_prompt: str) -> str:
    scenario = _pick_scenario(user_prompt)
    prompt_lower = system_prompt.lower()

    if "correlator agent" in prompt_lower:
        return json.dumps({
            "title": scenario["title"],
            "grouped_alert_ids": [1, 2],
            "reasoning": f"Alerts across {', '.join(scenario['services'])} occurred within seconds of each other.",
        })

    if "root-cause agent" in prompt_lower:
        return json.dumps({
            "root_cause": scenario["root_cause"],
            "confidence": round(random.uniform(0.75, 0.95), 2),
            "evidence": scenario["evidence"],
        })

    if "impact agent" in prompt_lower:
        return json.dumps({
            "affected_users": random.randint(30000, 150000),
            "affected_services": scenario["services"],
            "estimated_revenue_at_risk": round(random.uniform(5000, 50000), 2),
            "severity": "critical" if "redis" in scenario["title"].lower() else "high",
        })

    if "graph agent" in prompt_lower:
        return json.dumps({"cascade_summary": scenario["cascade"]})

    if "simulator agent" in prompt_lower:
        return json.dumps({"options": scenario["options"]})

    if "reporter agent" in prompt_lower:
        recommended = next((o for o in scenario["options"] if o["recommended"]), scenario["options"][0])
        return (
            f"# Incident Postmortem: {scenario['title']}\n\n"
            f"**Root Cause:** {scenario['root_cause']}\n\n"
            f"**Business Impact:** Services affected: {', '.join(scenario['services'])}.\n\n"
            f"**Remediation Taken:** {recommended['strategy']} — "
            f"recovery within {recommended['estimated_recovery_minutes']} minutes.\n\n"
            "**Lessons Learned:** Add proactive alerting before thresholds are breached; "
            "review capacity limits for affected services.\n\n"
            "*(This is mock data — set LLM_PROVIDER to a real provider for live analysis.)*"
        )

    return json.dumps({"note": "no mock handler matched; returning empty object"})
