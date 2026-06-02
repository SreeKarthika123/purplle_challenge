import argparse, json, requests

p = argparse.ArgumentParser()
p.add_argument("--file", default="data/events.jsonl")
p.add_argument("--api", default="http://localhost:8000/events/ingest")
p.add_argument("--batch-size", type=int, default=100)
args = p.parse_args()

batch = []
with open(args.file, encoding="utf-8") as f:
    for line in f:
        if line.strip():
            batch.append(json.loads(line))
        if len(batch) >= args.batch_size:
            print(requests.post(args.api, json={"events": batch}, timeout=30).json())
            batch = []
if batch:
    print(requests.post(args.api, json={"events": batch}, timeout=30).json())
