"""
Checker - URL and port health check implementations.
"""

import socket
import time
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

import requests


@dataclass
class CheckResult:
    name: str
    check_type: str
    status: str          # "up" | "down" | "degraded"
    response_time_ms: Optional[float]
    error: Optional[str]
    checked_at: str = field(default_factory=lambda: datetime.now().isoformat())
    details: dict = field(default_factory=dict)

    def is_healthy(self) -> bool:
        return self.status == "up"

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "type": self.check_type,
            "status": self.status,
            "response_time_ms": self.response_time_ms,
            "error": self.error,
            "checked_at": self.checked_at,
            **self.details,
        }


def check_url(monitor: dict) -> CheckResult:
    name = monitor["name"]
    url = monitor["url"]
    expected_status = monitor.get("expected_status", 200)
    timeout = monitor.get("timeout_seconds", 10)
    slow_threshold = monitor.get("alert_if_slower_than_ms")

    start = time.time()
    try:
        resp = requests.get(url, timeout=timeout, allow_redirects=True)
        elapsed_ms = (time.time() - start) * 1000

        if resp.status_code != expected_status:
            return CheckResult(
                name=name,
                check_type="url",
                status="down",
                response_time_ms=elapsed_ms,
                error=f"Expected HTTP {expected_status}, got {resp.status_code}",
                details={"url": url, "http_status": resp.status_code},
            )

        if slow_threshold and elapsed_ms > slow_threshold:
            return CheckResult(
                name=name,
                check_type="url",
                status="degraded",
                response_time_ms=elapsed_ms,
                error=f"Response time {elapsed_ms:.0f}ms exceeds threshold {slow_threshold}ms",
                details={"url": url, "http_status": resp.status_code},
            )

        return CheckResult(
            name=name,
            check_type="url",
            status="up",
            response_time_ms=elapsed_ms,
            error=None,
            details={"url": url, "http_status": resp.status_code},
        )

    except requests.Timeout:
        return CheckResult(name=name, check_type="url", status="down",
                           response_time_ms=None, error=f"Timeout after {timeout}s",
                           details={"url": url})
    except Exception as e:
        return CheckResult(name=name, check_type="url", status="down",
                           response_time_ms=None, error=str(e),
                           details={"url": url})


def check_port(monitor: dict) -> CheckResult:
    name = monitor["name"]
    host = monitor["host"]
    port = monitor["port"]
    timeout = monitor.get("timeout_seconds", 5)

    start = time.time()
    try:
        sock = socket.create_connection((host, port), timeout=timeout)
        sock.close()
        elapsed_ms = (time.time() - start) * 1000
        return CheckResult(
            name=name,
            check_type="port",
            status="up",
            response_time_ms=elapsed_ms,
            error=None,
            details={"host": host, "port": port},
        )
    except socket.timeout:
        return CheckResult(name=name, check_type="port", status="down",
                           response_time_ms=None, error=f"Connection timed out after {timeout}s",
                           details={"host": host, "port": port})
    except Exception as e:
        return CheckResult(name=name, check_type="port", status="down",
                           response_time_ms=None, error=str(e),
                           details={"host": host, "port": port})


def run_all_checks(monitors: list) -> list:
    results = []
    for monitor in monitors:
        check_type = monitor.get("type", "url")
        if check_type == "url":
            results.append(check_url(monitor))
        elif check_type == "port":
            results.append(check_port(monitor))
    return results
