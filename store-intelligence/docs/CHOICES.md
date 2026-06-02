# CHOICES.md

## Decision 1: Detection Model

Options considered were YOLOv8, RT-DETR, MediaPipe and a pure OpenCV background-subtraction approach. AI suggested YOLOv8 as the best first implementation because it has strong pre-trained person detection, is easy to install, and supports tracking workflows through the Ultralytics API.

I chose YOLOv8n for the initial implementation. The main reason is delivery risk. The challenge evaluates a full working system, so I prioritized a model that can produce reasonable person detections quickly on commodity hardware. RT-DETR may improve accuracy in some scenes but adds setup complexity. MediaPipe is lightweight but less suitable for CCTV store scenes with occlusion and wide angles. Background subtraction is fast but fragile under lighting changes and crowded movement.

For tracking, the real pipeline uses YOLO tracking IDs as a practical baseline. For a production version, I would upgrade to ByteTrack or StrongSORT and add appearance-based re-identification for re-entry cases.

## Decision 2: Event Schema Design

The event schema follows the challenge requirements closely: each event has a globally unique `event_id`, store and camera identifiers, visitor token, event type, timestamp, optional zone, dwell time, staff flag, confidence, and metadata. AI suggested adding raw bounding box coordinates and frame numbers into the top-level schema. I did not include them as required fields because the API scoring focuses on behavioral analytics, not CV debugging.

Instead, I kept business fields as first-class fields and left extra details inside `metadata.extra`. This makes endpoint logic simpler and preserves flexibility. For example, queue depth belongs in metadata because it applies only to billing queue events. The schema also preserves low-confidence events rather than suppressing them, which is important for auditability and confidence calibration.

## Decision 3: API Architecture

Options considered were FastAPI with SQLite, FastAPI with PostgreSQL, and Node.js with Express. AI suggested FastAPI because it provides strong Pydantic validation, OpenAPI docs, simple testing and good scoring-harness compatibility. I agreed.

I chose FastAPI + SQLAlchemy + SQLite for the default submission. SQLite is enough for local scoring and makes the repository easy to run. SQLAlchemy avoids locking the design to SQLite. If this were deployed to 40 stores, I would use PostgreSQL for persistence and Redis Streams or Kafka for event ingestion. I would also pre-aggregate hot metrics such as current queue depth and visitor counts to reduce query cost.

The API computes metrics directly from events for correctness and transparency. This is slightly less scalable than materialized aggregates, but it is easier to verify in a hiring challenge and easier to explain in follow-up questions.
