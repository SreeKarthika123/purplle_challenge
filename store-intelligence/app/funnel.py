from collections import defaultdict
from sqlalchemy.orm import Session
from .db import EventORM


def compute_funnel(db: Session, store_id: str) -> dict:
    events = db.query(EventORM).filter(EventORM.store_id == store_id, EventORM.is_staff == False).all()  # noqa: E712
    sessions = defaultdict(set)
    for e in events:
        if e.event_type in {"ENTRY", "REENTRY"}: sessions[e.visitor_id].add("entry")
        if e.event_type == "ZONE_ENTER": sessions[e.visitor_id].add("zone_visit")
        if e.event_type == "BILLING_QUEUE_JOIN": sessions[e.visitor_id].add("billing_queue")
    stages = ["entry", "zone_visit", "billing_queue", "purchase"]
    # Purchase is approximated by billing queue session because POS has no identity.
    counts = {
        "entry": sum("entry" in s for s in sessions.values()),
        "zone_visit": sum("zone_visit" in s for s in sessions.values()),
        "billing_queue": sum("billing_queue" in s for s in sessions.values()),
        "purchase": sum("billing_queue" in s for s in sessions.values()),
    }
    first = max(counts["entry"], 1)
    return {
        "store_id": store_id,
        "unit": "session",
        "stages": [{"stage": s, "count": counts[s], "dropoff_percent": round((1 - counts[s] / first) * 100, 2)} for s in stages],
    }
