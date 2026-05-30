"""Alerter - Slack and email notifications for monitor state changes."""

import json
import smtplib
from email.mime.text import MIMEText
from typing import Optional

import requests


class Alerter:
    def __init__(self, config: dict):
        self.slack_webhook = config.get("slack_webhook")
        self.smtp = config.get("smtp", {})
        self._state: dict = {}  # name -> last status

    def _changed(self, name: str, status: str) -> bool:
        prev = self._state.get(name)
        self._state[name] = status
        return prev != status

    def notify(self, result, alert_on_recovery: bool = True):
        if not self._changed(result.name, result.status):
            return

        if result.status == "up" and not alert_on_recovery:
            return

        emoji = {"up": "✅", "down": "🔴", "degraded": "⚠️"}.get(result.status, "❓")
        msg = f"{emoji} *{result.name}* is *{result.status.upper()}*"
        if result.error:
            msg += f"\n> {result.error}"
        if result.response_time_ms:
            msg += f"\n> Response: {result.response_time_ms:.0f}ms"

        if self.slack_webhook:
            self._send_slack(msg)

    def _send_slack(self, message: str):
        try:
            requests.post(self.slack_webhook, json={"text": message}, timeout=5)
        except Exception:
            pass
