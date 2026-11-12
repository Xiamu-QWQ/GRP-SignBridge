"""Score new, privately labelled MP4s through the localhost vocabulary API."""
import argparse
import csv
import json
import os
from pathlib import Path
import time

from recognition.smoke import multipart, request, require_real_service
from recognition.unisign_adapter import require_external_runtime


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest", type=Path, required=True, help="CSV: relative_path, intended_label, duration_seconds")
    p.add_argument("--video-root", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True, help="New private JSONL result file")
    p.add_argument("--port", type=int, default=4174)
    args = p.parse_args()
    os.umask(0o077)
    root = require_external_runtime(args.video_root)
    output = require_external_runtime(args.output)
    status = request(args.port, "GET", "/api/v2/status")
    require_real_service(status)
    if not status["vocabulary"]["available"]:
        raise RuntimeError("Install the project vocabulary head and restart the studio.")
    revision = status["vocabulary"]["revision"]
    with require_external_runtime(args.manifest).open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    if not rows:
        p.error("The manifest contains no recordings.")
    with output.open("x", encoding="utf-8") as record:
        for number, row in enumerate(rows, 1):
            path = (root / row["relative_path"]).resolve()
            if root not in path.parents or path.suffix.lower() != ".mp4":
                raise ValueError("Expected a project MP4 under --video-root.")
            body, headers = multipart({"path": path, "duration_seconds": float(row["duration_seconds"])}, mode="vocabulary")
            start = time.perf_counter()
            job = request(args.port, "POST", "/api/v2/translations", body, headers)
            address = "/api/v2/translations/" + job["id"]
            try:
                while job["status"] not in ("completed", "cancelled", "failed"):
                    if time.perf_counter() - start > 180:
                        raise TimeoutError("Video recognition timed out.")
                    time.sleep(.25)
                    job = request(args.port, "GET", address)
                if job["status"] != "completed":
                    entry = {"file": row["relative_path"], "expected": row["intended_label"], "correct": False,
                             "outcome": job["status"], "error": job.get("error"),
                             "request_seconds": round(time.perf_counter() - start, 3)}
                    record.write(json.dumps(entry, ensure_ascii=False) + "\n")
                    record.flush()
                    print(f"{number}/{len(rows)} · {job['status']}", flush=True)
                    continue
                result = job.get("result") or {}
                if (job["mode"] != "vocabulary" or result.get("example_only") is not False
                        or result.get("model_revision") != revision or result["decision"] not in ("recognized", "unknown")):
                    raise RuntimeError(f"Expected a result from the locked vocabulary model: {job.get('error')}")
                elapsed = round(time.perf_counter() - start, 3)
                expected = row["intended_label"]
                correct = result["text"] == expected if expected else result["decision"] == "unknown"
                entry = {"file": row["relative_path"], "expected": expected, "correct": correct,
                         "request_seconds": elapsed, "result": result}
                record.write(json.dumps(entry, ensure_ascii=False) + "\n")
                record.flush()
                print(f"{number}/{len(rows)} · {result['decision']} · {elapsed:.1f}s", flush=True)
            finally:
                request(args.port, "DELETE", address)


if __name__ == "__main__":
    main()
