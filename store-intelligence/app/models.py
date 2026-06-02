from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional
from pydantic import BaseModel, Field, field_validator


class EventType(str, Enum):
    ENTRY = "ENTRY"
    EXIT = "EXIT"
    ZONE_ENTER = "ZONE_ENTER"
    ZONE_EXIT = "ZONE_EXIT"
    ZONE_DWELL = "ZONE_DWELL"
    BILLING_QUEUE_JOIN = "BILLING_QUEUE_JOIN"
    BILLING_QUEUE_ABANDON = "BILLING_QUEUE_ABANDON"
    REENTRY = "REENTRY"


class EventMetadata(BaseModel):
    queue_depth: Optional[int] = None
    sku_zone: Optional[str] = None
    session_seq: Optional[int] = None
    extra: dict[str, Any] = Field(default_factory=dict)


class StoreEvent(BaseModel):
    event_id: str = Field(min_length=8)
    store_id: str
    camera_id: str
    visitor_id: str
    event_type: EventType
    timestamp: datetime
    zone_id: Optional[str] = None
    dwell_ms: int = Field(ge=0, default=0)
    is_staff: bool = False
    confidence: float = Field(ge=0.0, le=1.0, default=0.5)
    metadata: EventMetadata = Field(default_factory=EventMetadata)

    @field_validator("timestamp")
    @classmethod
    def ensure_utc(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)


class IngestRequest(BaseModel):
    events: list[StoreEvent] = Field(max_length=500)


class ErrorItem(BaseModel):
    index: int
    error: str


class IngestResponse(BaseModel):
    accepted: int
    duplicate: int
    failed: int
    errors: list[ErrorItem] = Field(default_factory=list)
