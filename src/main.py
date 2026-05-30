#!/usr/bin/env python3
"""Infra Health Monitor - CLI entry point."""

import sys
import time
from pathlib import Path

import click
import schedule
import yaml
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

sys.path.insert(0, str(Path(__file__).parent))
from checker import run_all_checks
from alerter import Alerter
from metrics import MetricsLogger
from dashboard import generate_dashboard

console = Console()


def run_checks(config: dict, alerter: Alerter, logger: MetricsLogger, dashboard_file: str):
    monitors = config.get("monitors", [])
    results = run_all_checks(monitors)

    table = Table(box=box.ROUNDED, show_header=True, header_style="bold magenta")
    table.add_column("Monitor", style="cyan", min_width=20)
    table.add_column("Type")
    table.add_column("Status")
    table.add_column("Response")
    table.add_column("Details")

    for r in results:
        icon = {"up": "✅", "down": "❌", "degraded": "⚠️"}.get(r.status, "?")
        table.add_row(
            r.name,
            r.check_type,
            f"{icon} {r.status}",
            f"{r.response_time_ms:.0f}ms" if r.response_time_ms else "—",
            r.error or "OK",
        )
        logger.log(r)
        alerter.notify(r, alert_on_recovery=config.get("settings", {}).get("alert_on_recovery", True))

    console.print(table)
    dashboard_path = generate_dashboard(results, dashboard_file)
    console.print(f"[dim]Dashboard: {dashboard_path}[/dim]")

    up = sum(1 for r in results if r.status == "up")
    console.print(f"[bold]{'✅' if up == len(results) else '⚠️'} {up}/{len(results)} healthy[/bold]\n")


@click.command()
@click.option("--config", "-c", default="config/monitors.yaml", help="Monitor config YAML")
@click.option("--interval", "-i", default=None, type=int, help="Run continuously every N seconds")
@click.option("--dashboard-only", is_flag=True, default=False, help="Generate dashboard without running checks")
def main(config, interval, dashboard_only):
    """Monitor infrastructure health — URLs, ports, services."""
    console.print(Panel("🔍 [bold cyan]Infra Health Monitor[/bold cyan]", subtitle="[dim]Python Automation[/dim]"))

    with open(config) as f:
        cfg = yaml.safe_load(f)

    settings = cfg.get("settings", {})
    dashboard_file = settings.get("dashboard_file", "dashboard/index.html")
    alerter = Alerter(settings)
    logger = MetricsLogger(settings.get("log_file", "logs/metrics.jsonl"))

    if dashboard_only:
        console.print("[yellow]Dashboard-only mode — skipping checks[/yellow]")
        return

    if interval:
        console.print(f"[yellow]Continuous mode:[/yellow] every {interval}s  |  Press Ctrl+C to stop\n")
        run_checks(cfg, alerter, logger, dashboard_file)
        schedule.every(interval).seconds.do(run_checks, config=cfg, alerter=alerter, logger=logger, dashboard_file=dashboard_file)
        try:
            while True:
                schedule.run_pending()
                time.sleep(1)
        except KeyboardInterrupt:
            console.print("\n[bold]Stopped.[/bold]")
    else:
        run_checks(cfg, alerter, logger, dashboard_file)


if __name__ == "__main__":
    main()
