"""Metrics - JSONL-based metrics logger for health check results."""

import json
from pathlib import Path
from datetime import datetime


class MetricsLogger:
    def __init__(self, log_path: str = "logs/metrics.jsonl"):
        self.path = Path(log_path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def log(self, result):
        entry = result.to_dict()
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")

    def recent(self, n: int = 100) -> list:
        if not self.path.exists():
            return []
        lines = self.path.read_text().strip().split("\n")
        lines = [l for l in lines if l.strip()]
        return [json.loads(l) for l in lines[-n:]]
