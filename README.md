# 🔍 Infra Health Monitor

A lightweight **infrastructure monitoring tool** that checks URLs, ports, and services on a schedule — alerts on failures, logs metrics over time, and exports a self-contained HTML dashboard.

## Features

- 🌐 **URL checks** — HTTP/HTTPS with status code & response time validation
- 🔌 **Port checks** — TCP connectivity for any host/port
- ⏱️ **Response time tracking** — baseline + anomaly detection
- 🔔 **Slack & email alerts** — notifies on first failure and recovery
- 📊 **HTML dashboard** — self-contained, auto-refreshing status page
- 📋 **Metrics log** — JSONL file, easy to feed into Grafana/Prometheus
- ⚙️ **YAML config** — add/remove checks without touching code
- 🔁 **Continuous mode** — runs every N seconds, built-in scheduler

## Quick Start

```bash
pip install -r requirements.txt

# Run once
python src/main.py --config config/monitors.yaml

# Run continuously every 60 seconds
python src/main.py --config config/monitors.yaml --interval 60

# Generate dashboard only
python src/main.py --config config/monitors.yaml --dashboard-only
```

## Config

```yaml
settings:
  interval_seconds: 60
  alert_on_recovery: true
  log_file: logs/metrics.jsonl
  dashboard_file: dashboard/index.html
  slack_webhook: "https://hooks.slack.com/services/YOUR/WEBHOOK/URL"

monitors:
  - name: "My API"
    type: url
    url: "https://api.myapp.com/health"
    expected_status: 200
    timeout_seconds: 10
    alert_if_slower_than_ms: 2000

  - name: "Database"
    type: port
    host: "db.myapp.com"
    port: 5432
    timeout_seconds: 5

  - name: "Redis"
    type: port
    host: "redis.myapp.com"
    port: 6379
```

## Dashboard

Running generates `dashboard/index.html` — a self-contained status page you can open in any browser or serve via Nginx.

## Architecture

```
infra-health-monitor/
├── src/
│   ├── main.py           # CLI entry point & scheduler
│   ├── checker.py        # URL & port health checkers
│   ├── alerter.py        # Slack & email notifications
│   ├── metrics.py        # JSONL metrics logger
│   └── dashboard.py      # HTML dashboard generator
├── config/
│   └── monitors.yaml
├── logs/
└── tests/
```

## License

MIT
