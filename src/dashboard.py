"""Dashboard - Generates a self-contained HTML status page."""

from datetime import datetime
from pathlib import Path
from jinja2 import Environment

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta http-equiv="refresh" content="60">
<title>Infrastructure Status</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #0f172a; color: #e2e8f0; }
  .header { background: #1e293b; padding: 24px 32px; border-bottom: 1px solid #334155; display: flex; justify-content: space-between; align-items: center; }
  .header h1 { font-size: 20px; font-weight: 700; color: #f8fafc; }
  .header .meta { font-size: 13px; color: #64748b; }
  .overall { text-align: center; padding: 32px; }
  .overall .badge { display: inline-block; padding: 10px 28px; border-radius: 999px; font-size: 16px; font-weight: 700; }
  .badge.all-good { background: #064e3b; color: #34d399; }
  .badge.issues { background: #450a0a; color: #f87171; }
  .container { max-width: 900px; margin: 0 auto; padding: 20px; }
  .monitor { background: #1e293b; border-radius: 10px; padding: 18px 22px; margin-bottom: 12px; display: flex; justify-content: space-between; align-items: center; border-left: 4px solid #334155; }
  .monitor.up { border-left-color: #10b981; }
  .monitor.down { border-left-color: #ef4444; }
  .monitor.degraded { border-left-color: #f59e0b; }
  .monitor .name { font-weight: 600; font-size: 15px; }
  .monitor .detail { font-size: 12px; color: #64748b; margin-top: 4px; }
  .monitor .status { font-size: 13px; font-weight: 700; padding: 4px 12px; border-radius: 999px; }
  .status.up { background: #064e3b; color: #34d399; }
  .status.down { background: #450a0a; color: #f87171; }
  .status.degraded { background: #451a03; color: #fbbf24; }
  .footer { text-align: center; padding: 24px; color: #475569; font-size: 12px; }
</style>
</head>
<body>
<div class="header">
  <h1>🔍 Infrastructure Status</h1>
  <div class="meta">Updated: {{ generated_at }} · Auto-refreshes every 60s</div>
</div>
<div class="overall">
  {% if all_healthy %}
  <div class="badge all-good">✅ All Systems Operational</div>
  {% else %}
  <div class="badge issues">🔴 {{ down_count }} Issue(s) Detected</div>
  {% endif %}
</div>
<div class="container">
  {% for r in results %}
  <div class="monitor {{ r.status }}">
    <div>
      <div class="name">{{ r.name }}</div>
      <div class="detail">
        {{ r.check_type | upper }} ·
        {% if r.response_time_ms %}{{ "%.0f"|format(r.response_time_ms) }}ms · {% endif %}
        {{ r.checked_at }}
        {% if r.error %} · {{ r.error }}{% endif %}
      </div>
    </div>
    <div class="status {{ r.status }}">{{ r.status | upper }}</div>
  </div>
  {% endfor %}
</div>
<div class="footer">Infra Health Monitor · {{ generated_at }}</div>
</body>
</html>"""


def generate_dashboard(results: list, output_path: str = "dashboard/index.html"):
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    result_dicts = [r.to_dict() for r in results]
    all_healthy = all(r.is_healthy() for r in results)
    down_count = sum(1 for r in results if not r.is_healthy())

    env = Environment()
    tmpl = env.from_string(TEMPLATE)
    html = tmpl.render(
        results=result_dicts,
        generated_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        all_healthy=all_healthy,
        down_count=down_count,
    )
    Path(output_path).write_text(html, encoding="utf-8")
    return output_path
