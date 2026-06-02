from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from .db import EventORM


def active_anomalies(db: Session, store_id: str) -> dict:
    now = datetime.now(timezone.utc)
    recent = db.query(EventORM).filter(EventORM.store_id == store_id, EventORM.timestamp >= now - timedelta(minutes=30)).all()
    anomalies = []
    max_queue = 0
    visited_zones = set()
    for e in recent:
        if e.zone_id: visited_zones.add(e.zone_id)
        if e.event_type == "BILLING_QUEUE_JOIN":
            max_queue = max(max_queue, (e.metadata_json or {}).get("queue_depth") or 0)
    if max_queue >= 6:
        anomalies.append({"type": "BILLING_QUEUE_SPIKE", "severity": "WARN", "suggested_action": "Open another billing counter or assign staff to checkout."})
    if not recent:
        anomalies.append({"type": "STALE_OR_EMPTY_FEED", "severity": "INFO", "suggested_action": "Check camera feed and event producer status."})
    expected = {"ZONE_SKINCARE", "ZONE_MAKEUP", "ZONE_BILLING"}
    for zone in sorted(expected - visited_zones):
        anomalies.append({"type": "DEAD_ZONE", "severity": "INFO", "zone_id": zone, "suggested_action": "Verify layout mapping or merchandising for this zone."})
    return {"store_id": store_id, "anomalies": anomalies}
