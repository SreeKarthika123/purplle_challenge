from datetime import datetime, timedelta, timezone
from collections import defaultdict
from sqlalchemy.orm import Session
from .db import EventORM


def today_events(db: Session, store_id: str):
    start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    return db.query(EventORM).filter(EventORM.store_id == store_id, EventORM.timestamp >= start).all()


def compute_metrics(db: Session, store_id: str) -> dict:
    events = [e for e in today_events(db, store_id) if not e.is_staff]
    visitors = {e.visitor_id for e in events if e.event_type in {"ENTRY", "REENTRY", "ZONE_ENTER", "BILLING_QUEUE_JOIN"}}
    converted = {e.visitor_id for e in events if e.event_type == "BILLING_QUEUE_JOIN"}
    dwell_by_zone = defaultdict(list)
    queue_depth = 0
    abandons = 0
    for e in events:
        if e.event_type == "ZONE_DWELL" and e.zone_id:
            dwell_by_zone[e.zone_id].append(e.dwell_ms)
        if e.event_type == "BILLING_QUEUE_JOIN":
            queue_depth = max(queue_depth, (e.metadata_json or {}).get("queue_depth") or 0)
        if e.event_type == "BILLING_QUEUE_ABANDON":
            abandons += 1
    avg_dwell = {z: round(sum(v) / len(v), 2) for z, v in dwell_by_zone.items() if v}
    total = len(visitors)
    return {
        "store_id": store_id,
        "unique_visitors": total,
        "conversion_rate": round((len(converted) / total) * 100, 2) if total else 0.0,
        "avg_dwell_ms_per_zone": avg_dwell,
        "current_queue_depth": queue_depth,
        "abandonment_rate": round((abandons / max(len(converted), 1)) * 100, 2),
        "event_count": len(events),
    }


def heatmap(db: Session, store_id: str) -> dict:
    events = [e for e in today_events(db, store_id) if not e.is_staff and e.zone_id]
    visits, dwell = defaultdict(int), defaultdict(list)
    sessions = {e.visitor_id for e in events}
    for e in events:
        if e.event_type == "ZONE_ENTER": visits[e.zone_id] += 1
        if e.event_type == "ZONE_DWELL": dwell[e.zone_id].append(e.dwell_ms)
    max_visit = max(visits.values()) if visits else 1
    return {
        "store_id": store_id,
        "data_confidence": "LOW" if len(sessions) < 20 else "HIGH",
        "zones": [
            {
                "zone_id": z,
                "visit_frequency": c,
                "heat_score": round(c / max_visit * 100, 2),
                "avg_dwell_ms": round(sum(dwell[z]) / len(dwell[z]), 2) if dwell[z] else 0,
            }
            for z, c in visits.items()
        ],
    }
