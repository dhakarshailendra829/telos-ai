"""Generate synthetic alert data for demo/testing and write to data/sample_alerts.json."""
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

SERVICES = ["redis", "auth-service", "payment-api", "recharge-api", "billing-db"]
SOURCES = ["Prometheus", "Zabbix", "Datadog"]

SCENARIOS = [
    {
        "title": "Redis failure cascading to payments",
        "alerts": [
            {"service": "redis", "message": "Redis connection pool exhausted"},
            {"service": "auth-service", "message": "Auth requests timing out"},
            {"service": "payment-api", "message": "Payment API 5xx error rate spike"},
        ],
    },
    {
        "title": "Billing DB slow queries",
        "alerts": [
            {"service": "billing-db", "message": "Query latency p99 > 5s"},
            {"service": "recharge-api", "message": "Recharge API request queue backing up"},
        ],
    },
]


def generate(n_batches: int = 10) -> list[list[dict]]:
    batches = []
    for _ in range(n_batches):
        scenario = random.choice(SCENARIOS)
        base_time = datetime.utcnow() - timedelta(minutes=random.randint(0, 500))
        batch = []
        for i, a in enumerate(scenario["alerts"]):
            batch.append({
                "source": random.choice(SOURCES),
                "service": a["service"],
                "message": a["message"],
                "raw_payload": {"scenario": scenario["title"]},
                "severity": random.choice(["medium", "high", "critical"]),
                "timestamp": (base_time + timedelta(seconds=i * 15)).isoformat(),
            })
        batches.append(batch)
    return batches


if __name__ == "__main__":
    output_path = Path(__file__).resolve().parent.parent / "data" / "sample_alerts.json"
    output_path.parent.mkdir(exist_ok=True)
    batches = generate()
    output_path.write_text(json.dumps(batches, indent=2))
    print(f"Wrote {len(batches)} alert batches to {output_path}")
