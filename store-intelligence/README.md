# Store Intelligence System — Purplle Tech Challenge 2026

AI-powered offline store intelligence from CCTV footage, event ingestion, real-time analytics, anomalies, and dashboard.

## Camera / Zone Mapping

| Camera | Purpose | Zones |
|---|---|---|
| CAM1 | Skincare area | ZONE_SKINCARE, ZONE_CLEANSERS, ZONE_MOISTURIZER |
| CAM2 | Makeup area | ZONE_MAKEUP, ZONE_LIPSTICK, ZONE_FACE |
| CAM3 | Entry / exit | ENTRY_EXIT |
| CAM4 | Backroom / staff activity | ZONE_STORAGE_BACKROOM, ZONE_STAFF_ACTIVITY, ZONE_INVENTORY_PACKING |
| CAM5 | Billing | ZONE_BILLING, ZONE_BILLING_QUEUE, ZONE_CHECKOUT_COUNTER |

## Run in 5 commands

```bash
git clone <your-repo-url>
cd store-intelligence
docker compose up --build
python -m pipeline.detect --simulate --camera-id CAM3 --output data/events.jsonl
python scripts/ingest_jsonl.py --file data/events.jsonl
```

Open API docs: `http://localhost:8000/docs`

## Real video pipeline

Do not commit videos to GitHub. Put local videos under `data/videos/`:

```bash
python -m pipeline.detect --video "data/videos/CAM 3.mp4" --camera-id CAM3 --output data/events.jsonl
python -m pipeline.detect --video "data/videos/CAM 5.mp4" --camera-id CAM5 --output data/events.jsonl
python scripts/ingest_jsonl.py --file data/events.jsonl
```

Real detection uses YOLOv8 tracking if `ultralytics` is installed. The default repository keeps dependencies lighter for Docker acceptance. For real detection, run:

```bash
pip install ultralytics
```

## API Endpoints

- `POST /events/ingest` — validates, deduplicates and stores up to 500 events.
- `GET /stores/{id}/metrics` — unique visitors, conversion rate, dwell, queue, abandonment.
- `GET /stores/{id}/funnel` — Entry → Zone Visit → Billing Queue → Purchase.
- `GET /stores/{id}/heatmap` — zone frequency and normalized heat score.
- `GET /stores/{id}/anomalies` — queue spike, dead zone, stale feed.
- `GET /health` — service status and stale feed warning.

## Dashboard

```bash
python dashboard/terminal_dashboard.py
```

## Tests

```bash
pytest --cov=app --cov-report=term-missing
```

## Dataset Policy

Dataset files, CCTV videos, POS CSVs and Excel layouts are intentionally ignored in `.gitignore` and should not be committed.
