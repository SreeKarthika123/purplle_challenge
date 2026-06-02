import json, uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from .config import STORE_ID

class EventEmitter:
    def __init__(self, output_path: str):
        self.output_path = Path(output_path)
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        self.seq: dict[str, int] = {}

    def emit(self, camera_id: str, visitor_id: str, event_type: str, ts: datetime, zone_id=None, dwell_ms=0, is_staff=False, confidence=0.7, queue_depth=None):
        self.seq[visitor_id] = self.seq.get(visitor_id, 0) + 1
        event = {
            "event_id": str(uuid.uuid4()),
            "store_id": STORE_ID,
            "camera_id": camera_id,
            "visitor_id": visitor_id,
            "event_type": event_type,
            "timestamp": ts.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
            "zone_id": zone_id,
            "dwell_ms": dwell_ms,
            "is_staff": bool(is_staff),
            "confidence": round(float(confidence), 3),
            "metadata": {"queue_depth": queue_depth, "sku_zone": zone_id, "session_seq": self.seq[visitor_id]},
        }
        with self.output_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(event) + "\n")
        return event

def timestamp_from_frame(start_iso: str, frame_idx: int, fps: float) -> datetime:
    base = datetime.fromisoformat(start_iso.replace("Z", "+00:00"))
    return base + timedelta(seconds=frame_idx / max(fps, 1))
