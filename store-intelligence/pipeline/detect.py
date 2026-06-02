"""Detection pipeline.

Run real mode when ultralytics is installed:
    python -m pipeline.detect --video "data/videos/CAM 3.mp4" --camera-id CAM3 --output data/events.jsonl

For quick API testing without GPU/model downloads:
    python -m pipeline.detect --simulate --camera-id CAM3 --output data/events.jsonl
"""
import argparse, random
from datetime import datetime, timedelta, timezone
from pathlib import Path
from .config import CAMERA_ZONES
from .emit import EventEmitter, timestamp_from_frame


def simulated_events(camera_id: str, output: str):
    emitter = EventEmitter(output)
    now = datetime.now(timezone.utc).replace(microsecond=0)
    zones = CAMERA_ZONES.get(camera_id, [None])
    for i in range(30):
        visitor = f"VIS_{i//3:04d}"
        ts = now + timedelta(seconds=i * 20)
        if camera_id == "CAM3":
            emitter.emit(camera_id, visitor, "ENTRY", ts, None, confidence=0.9)
        elif camera_id == "CAM5":
            emitter.emit(camera_id, visitor, "BILLING_QUEUE_JOIN", ts, "ZONE_BILLING_QUEUE", confidence=0.85, queue_depth=random.randint(1, 7))
        else:
            zone = random.choice([z for z in zones if not z.startswith("ZONE_STAFF")])
            emitter.emit(camera_id, visitor, "ZONE_ENTER", ts, zone, confidence=0.82)
            emitter.emit(camera_id, visitor, "ZONE_DWELL", ts + timedelta(seconds=30), zone, dwell_ms=30000, confidence=0.8)
    print(f"Wrote simulated events to {output}")


def run_video(video: str, camera_id: str, output: str, start_iso: str):
    try:
        import cv2
        from ultralytics import YOLO
    except Exception as exc:
        raise RuntimeError("Install ultralytics for real detection or use --simulate") from exc
    model = YOLO("yolov8n.pt")
    cap = cv2.VideoCapture(video)
    fps = cap.get(cv2.CAP_PROP_FPS) or 15
    emitter = EventEmitter(output)
    track_seen = set()
    frame_idx = 0
    zones = CAMERA_ZONES.get(camera_id, [None])
    zone = zones[0] if camera_id != "CAM3" else None
    while cap.isOpened():
        ok, frame = cap.read()
        if not ok:
            break
        if frame_idx % int(max(fps, 1) * 2) == 0:  # sample every 2 seconds
            results = model.track(frame, persist=True, classes=[0], conf=0.25, verbose=False)
            ts = timestamp_from_frame(start_iso, frame_idx, fps)
            for r in results:
                if r.boxes is None or r.boxes.id is None:
                    continue
                for box, tid, conf in zip(r.boxes.xyxy.cpu().numpy(), r.boxes.id.cpu().numpy(), r.boxes.conf.cpu().numpy()):
                    visitor = f"VIS_{int(tid):06d}"
                    is_staff = camera_id == "CAM4"
                    if visitor not in track_seen:
                        track_seen.add(visitor)
                        if camera_id == "CAM3":
                            emitter.emit(camera_id, visitor, "ENTRY", ts, None, is_staff=is_staff, confidence=float(conf))
                        elif camera_id == "CAM5":
                            emitter.emit(camera_id, visitor, "BILLING_QUEUE_JOIN", ts, "ZONE_BILLING_QUEUE", is_staff=is_staff, confidence=float(conf), queue_depth=len(track_seen))
                        else:
                            emitter.emit(camera_id, visitor, "ZONE_ENTER", ts, zone, is_staff=is_staff, confidence=float(conf))
        frame_idx += 1
    cap.release()
    print(f"Wrote events to {output}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--video")
    p.add_argument("--camera-id", required=True)
    p.add_argument("--output", default="data/events.jsonl")
    p.add_argument("--start-iso", default="2026-04-10T10:00:00Z")
    p.add_argument("--simulate", action="store_true")
    args = p.parse_args()
    if args.simulate:
        simulated_events(args.camera_id, args.output)
    else:
        if not args.video or not Path(args.video).exists():
            raise FileNotFoundError("Pass --video path or use --simulate")
        run_video(args.video, args.camera_id, args.output, args.start_iso)

if __name__ == "__main__":
    main()
