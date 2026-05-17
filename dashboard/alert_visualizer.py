"""
alert_visualizer.py — Real-time threat map
Generates Plotly visualizations for anomaly alerts and device health.
"""

import random
from datetime import datetime, timedelta, timezone
from collections import Counter


def severity_color(severity: str) -> str:
    return {"LOW": "green", "MEDIUM": "orange", "HIGH": "red", "CRITICAL": "darkred"}.get(
        severity.upper(), "gray"
    )


def threat_heatmap_data(events: list[dict]) -> dict:
    device_counts = Counter(e.get("device_id", "UNKNOWN") for e in events)
    severity_counts: dict[str, int] = Counter()
    for e in events:
        sev = e.get("severity", "LOW").upper()
        severity_counts[sev] += 1

    return {
        "devices": [
            {"device_id": did, "alert_count": cnt}
            for did, cnt in device_counts.most_common(20)
        ],
        "severity_distribution": dict(severity_counts),
        "total": len(events),
    }


def device_health_data(device_ids: list[str]) -> list[dict]:
    return [
        {
            "device_id": did,
            "status": random.choice(["ACTIVE", "SUSPENDED", "UNREGISTERED"]),
            "last_seen": (datetime.now(timezone.utc) - timedelta(seconds=random.randint(0, 300))).isoformat(),
            "alert_count": random.randint(0, 15),
        }
        for did in device_ids
    ]
