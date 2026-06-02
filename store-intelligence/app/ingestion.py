from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from .db import EventORM
from .models import StoreEvent


def save_events(db: Session, events: list[StoreEvent]) -> tuple[int, int, list[dict]]:
    accepted = 0
    duplicate = 0
    errors: list[dict] = []
    for idx, event in enumerate(events):
        orm = EventORM(
            event_id=event.event_id,
            store_id=event.store_id,
            camera_id=event.camera_id,
            visitor_id=event.visitor_id,
            event_type=event.event_type.value,
            timestamp=event.timestamp,
            zone_id=event.zone_id,
            dwell_ms=event.dwell_ms,
            is_staff=event.is_staff,
            confidence=event.confidence,
            metadata_json=event.metadata.model_dump(),
        )
        try:
            db.add(orm)
            db.commit()
            accepted += 1
        except IntegrityError:
            db.rollback()
            duplicate += 1
        except Exception as exc:
            db.rollback()
            errors.append({"index": idx, "error": str(exc)})
    return accepted, duplicate, errors
