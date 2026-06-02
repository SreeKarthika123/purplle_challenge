from datetime import datetime, timezone
from sqlalchemy.orm import Session
from sqlalchemy import func
from .db import EventORM


def health_status(db: Session) -> dict:
    rows = db.query(EventORM.store_id, func.max(EventORM.timestamp)).group_by(EventORM.store_id).all()
    stores = []
    now = datetime.now(timezone.utc)
    for store_id, ts in rows:
        if ts and ts.tzinfo is None:
            ts = ts.replace(tzinfo=timezone.utc)
        lag_min = round((now - ts).total_seconds() / 60, 2) if ts else None
        stores.append({"store_id": store_id, "last_event_timestamp": ts.isoformat() if ts else None, "warning": "STALE_FEED" if lag_min is not None and lag_min > 10 else None})
    return {"status": "ok", "stores": stores}
