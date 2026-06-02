import time, requests
from rich.console import Console
from rich.table import Table

API = "http://localhost:8000"
STORE_ID = "STORE_BLR_BRIGADE"
console = Console()

while True:
    try:
        metrics = requests.get(f"{API}/stores/{STORE_ID}/metrics", timeout=5).json()
        anomalies = requests.get(f"{API}/stores/{STORE_ID}/anomalies", timeout=5).json()
        table = Table(title="Live Store Intelligence")
        table.add_column("Metric")
        table.add_column("Value")
        for key in ["unique_visitors", "conversion_rate", "current_queue_depth", "abandonment_rate", "event_count"]:
            table.add_row(key, str(metrics.get(key)))
        table.add_row("active_anomalies", str(len(anomalies.get("anomalies", []))))
        console.clear()
        console.print(table)
    except Exception as exc:
        console.print(f"Dashboard waiting for API: {exc}")
    time.sleep(3)
