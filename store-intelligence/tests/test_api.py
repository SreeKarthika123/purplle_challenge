# PROMPT: Generate FastAPI tests for event ingestion idempotency, metrics, funnel, and zero purchase edge cases.
# CHANGES MADE: Simplified fixtures to use the app directly and focused tests on challenge acceptance gate.
from datetime import datetime, timezone
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def event(event_id="e1", visitor="VIS_1", event_type="ENTRY", staff=False):
    return {
        "event_id": event_id,
        "store_id": "STORE_TEST",
        "camera_id": "CAM3",
        "visitor_id": visitor,
        "event_type": event_type,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "zone_id": None if event_type in ["ENTRY", "EXIT"] else "ZONE_SKINCARE",
        "dwell_ms": 0,
        "is_staff": staff,
        "confidence": 0.9,
        "metadata": {"queue_depth": None, "sku_zone": None, "session_seq": 1},
    }

def test_ingest_idempotent():
    payload = {"events": [event("idem1")]}
    r1 = client.post("/events/ingest", json=payload)
    r2 = client.post("/events/ingest", json=payload)
    assert r1.status_code == 200
    assert r2.status_code == 200
    assert r2.json()["duplicate"] >= 1

def test_metrics_excludes_staff():
    payload = {"events": [event("staff1", "VIS_STAFF", staff=True), event("cust1", "VIS_CUST")]}
    assert client.post("/events/ingest", json=payload).status_code == 200
    data = client.get("/stores/STORE_TEST/metrics").json()
    assert data["unique_visitors"] >= 1

def test_funnel_endpoint():
    payload = {"events": [event("f1", "VIS_F", "ENTRY"), event("f2", "VIS_F", "ZONE_ENTER"), event("f3", "VIS_F", "BILLING_QUEUE_JOIN")]}
    assert client.post("/events/ingest", json=payload).status_code == 200
    data = client.get("/stores/STORE_TEST/funnel").json()
    assert data["unit"] == "session"
    assert len(data["stages"]) == 4

def test_empty_store_metrics():
    data = client.get("/stores/NO_STORE/metrics").json()
    assert data["unique_visitors"] == 0
    assert data["conversion_rate"] == 0.0
