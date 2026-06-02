# DESIGN.md

## Architecture Overview

This project implements a complete Store Intelligence System for a physical retail store. The pipeline starts from CCTV footage and ends with queryable analytics APIs. The system is split into two main layers: a detection pipeline and an intelligence API.

The detection pipeline reads camera footage, detects people, assigns visitor tokens, maps activity to camera zones, and emits structured JSONL events. The main event types are ENTRY, EXIT, ZONE_ENTER, ZONE_DWELL, BILLING_QUEUE_JOIN, BILLING_QUEUE_ABANDON and REENTRY. The current implementation supports both simulated event generation for reliable API testing and a real YOLOv8-based detection path for actual videos.

The camera mapping is based on the provided store footage. CAM1 maps to skincare zones, CAM2 maps to makeup zones, CAM3 is entry/exit, CAM4 is treated as backroom/staff/inventory area, and CAM5 is billing/queue/checkout. This mapping keeps business metrics clean because CAM4 activity is more likely to be staff or operational movement, not customer shopping intent.

The API layer is built with FastAPI and SQLAlchemy. It exposes ingestion, metrics, funnel, heatmap, anomaly and health endpoints. SQLite is used by default because it is simple to run inside Docker and sufficient for a hiring challenge. The schema is event-first so all metrics can be recomputed from raw events. This keeps the design auditable and makes it easier to debug follow-up questions.

## Data Flow

1. CCTV clips are processed by `pipeline.detect`.
2. The pipeline emits JSONL events to `data/events.jsonl`.
3. `scripts/ingest_jsonl.py` batches events into `POST /events/ingest`.
4. The API validates events, deduplicates by `event_id`, and stores them.
5. Metrics, funnel, heatmap and anomaly endpoints compute results from stored events.
6. The terminal dashboard polls API endpoints and displays live values.

## AI-Assisted Decisions

First, AI was used to compare YOLOv8, RT-DETR and MediaPipe for the detection layer. AI suggested YOLOv8 because it is simple to start, has strong person detection support, and integrates easily with tracking. I agreed with this choice because the challenge rewards a working end-to-end system more than a complex but unfinished model.

Second, AI suggested using a message broker like Kafka or Redis Streams for event streaming. I rejected that for the first version because it increases setup complexity. For this challenge, JSONL replay plus HTTP ingest provides a clear, testable event stream while still matching the required event-driven design. In a real 40-store deployment, Redis Streams or Kafka would be the next upgrade.

Third, AI suggested PostgreSQL for storage. I chose SQLite by default because the acceptance gate requires easy `docker compose up` execution with no manual setup. The SQLAlchemy layer keeps the system portable, so PostgreSQL can be added later by changing `DATABASE_URL`.

## Production Readiness

The API is containerized with Docker Compose. Ingestion is idempotent by `event_id`. Structured logs include trace ID, endpoint, latency and status code. The health endpoint reports last event timestamps and flags stale feeds. Tests cover idempotency, staff exclusion, funnel response and empty-store behavior.
