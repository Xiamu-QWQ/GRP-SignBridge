"""Prepare and reproduce the pinned ASL single-clip inference pipeline.

Run from the repository: python -m recognition.stage_a --help
This is an offline reproduction CLI, not a live prediction API.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import time
import traceback
import zipfile

from recognition.unisign_adapter import (
    configure_local_cache, read_sample_manifest, require_external_runtime, sha256_file,
    validate_identity, verify_assets, verify_upstream,
)


LOCK_PATH = Path(__file__).parent / "configs" / "stage-a-assets.json"
DEFAULT_RUNTIME = Path(__file__).resolve().parents[2] / "runtime" / "unisign-stage-a"
DEFAULT_ASSETS = Path(__file__).resolve().parents[1] / "artifacts" / "stage-a"
MAX_FRAME_LIMIT = 1024


def read_lock():
    lock = json.loads(LOCK_PATH.read_text())
    validate_identity(lock)
    return lock


def full_frame_counts(samples):
    counts = [sample.get("video", {}).get("frames", sample.get("frames", 0)) for sample in samples]
    if not counts or not all(type(count) is int and count > 0 for count in counts):
        raise ValueError("Full-frame samples need verified positive frame counts")
    return counts


def prepare(runtime: Path, assets: Path, lock: dict):
    runtime.mkdir(parents=True, exist_ok=True)
    assets.mkdir(parents=True, exist_ok=True)
    source = runtime / "upstream" / "Uni-Sign"
    if not source.exists():
        source.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", "--filter=blob:none", "--no-checkout", lock["upstream"]["url"], str(source)], check=True)
        subprocess.run(["git", "-C", str(source), "checkout", "--detach", lock["upstream"]["commit"]], check=True)
    verify_upstream(runtime, lock)
    for item in lock["downloads"]:
        target = (assets / item["path"]).resolve()
        if assets not in target.parents:
            raise ValueError("Unsafe asset destination")
        if item.get("optional_after_extract") and not target.exists():
            derived = [part for part in lock["derived"] if part["source_archive"] == item["path"]]
            if derived and all((assets / part["path"]).is_file()
                               and (assets / part["path"]).stat().st_size == part["size"]
                               and sha256_file(assets / part["path"]) == part["sha256"] for part in derived):
                continue
        if target.is_file() and target.stat().st_size == item["size"]:
            if sha256_file(target) == item["sha256"]:
                print("Verified", item["path"], flush=True)
                continue
        target.parent.mkdir(parents=True, exist_ok=True)
        if shutil.disk_usage(assets).free < item["size"] + 6 * 1024**3:
            raise RuntimeError("Download would leave less than the 6 GiB disk reserve")
        partial = target.with_name(target.name + ".part")
        print("Downloading", item["path"], flush=True)
        subprocess.run([
            "curl", "--compressed", "--fail", "--location", "--retry", "2",
            "--connect-timeout", "20", "--max-time", "900", "--silent", "--show-error",
            "--continue-at", "-", "--output", str(partial), item["url"],
        ], check=True)
        if partial.stat().st_size != item["size"] or sha256_file(partial) != item["sha256"]:
            raise ValueError(f"Downloaded file failed integrity check: {item['path']}")
        partial.replace(target)
    for item in lock["derived"]:
        destination = assets / item["path"]
        if destination.is_file() and sha256_file(destination) == item["sha256"]:
            continue
        with zipfile.ZipFile(assets / item["source_archive"]) as archive:
            payload = archive.read(item["archive_member"])
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(payload)
    verified = verify_assets(assets, lock)
    (assets / "samples").mkdir(exist_ok=True)
    (assets / "samples" / "manifest.json").write_text(json.dumps({
        "dataset": "How2Sign", "language": "ASL", "selection": lock["sample_selection"],
        "samples": lock["samples"],
    }, indent=2, ensure_ascii=False) + "\n")
    (runtime / "verified-assets.json").write_text(json.dumps({
        "verified_at_utc": datetime.now(timezone.utc).isoformat(), "assets": verified,
        "upstream_commit": lock["upstream"]["commit"],
    }, indent=2) + "\n")
    print(f"Prepared and verified {len(verified)} files in {assets}")


def infer(args, runtime: Path, assets: Path, lock: dict):
    configure_local_cache(runtime)
    from recognition.unisign_adapter import (
        extract_pose, load_pose_model, load_preprocessing, load_translation_model,
        preprocess_pose, translate,
    )
    import numpy as np
    import torch
    import transformers
    import onnxruntime

    source = verify_upstream(runtime, lock)
    samples = lock["samples"]
    require_full_frames = False
    if args.sample_manifest:
        sample_document, samples = read_sample_manifest(args.sample_manifest)
        require_full_frames = bool(sample_document.get("require_full_frame_input", False))
    elif args.video:
        samples = []
        for path in args.video:
            path = path.expanduser().resolve()
            if not path.is_file():
                raise FileNotFoundError("The requested local video does not exist")
            digest = sha256_file(path)
            samples.append({"clip_id": "local-" + digest[:16], "path": str(path),
                            "reference": None, "sha256": digest,
                            "dataset": "unverified_local_input", "split": "not_assigned"})
    elif args.clip:
        samples = [sample for sample in samples if sample["clip_id"] in args.clip]
        if len(samples) != len(set(args.clip)):
            raise ValueError("Unknown clip id; use one from the locked public ASL sample manifest")
    if args.limit is not None:
        samples = samples[:args.limit]
    if require_full_frames:
        counts = full_frame_counts(samples)
        if max(counts) > args.max_frames:
            raise ValueError(f"This context collection requires all frames; select --max-frames {MAX_FRAME_LIMIT} instead of sampling")
    verify_assets(assets, lock, samples)
    source_splits = sorted({sample["split"] for sample in samples})
    sample_split = source_splits[0] if len(source_splits) == 1 else "mixed"
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = runtime / "runs" / (stamp + "-" + args.device + "-" + args.precision)
    run_dir.mkdir(parents=True, exist_ok=False)
    repo = Path(__file__).resolve().parents[1]
    commit = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    status = subprocess.run(["git", "-C", str(repo), "status", "--porcelain"], capture_output=True, text=True, check=True).stdout
    report = {
        "started_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "running", "purpose": "functional_reproduction_not_accuracy",
        "model_dataset": "How2Sign", "sign_language": "ASL",
        "sample_dataset": "unverified_local_input" if args.video else "How2Sign",
        "sample_split": sample_split,
        "sample_manifest": {"path": str(args.sample_manifest.expanduser().resolve()),
                            "sha256": sha256_file(args.sample_manifest.expanduser().resolve())}
                           if args.sample_manifest else None,
        "repository_commit": commit, "repository_has_local_changes": bool(status),
        "adapter_sha256": {name: sha256_file(Path(__file__).parent / name) for name in ["stage_a.py", "unisign_adapter.py"]},
        "asset_lock_sha256": sha256_file(LOCK_PATH),
        "upstream_commit": lock["upstream"]["commit"],
        "checkpoint_sha256": lock["checkpoint"]["sha256"],
        "asset_root": str(assets), "runtime_root": str(runtime),
        "environment": {"python": sys.version.split()[0], "platform": platform.platform(),
                        "torch": torch.__version__, "transformers": transformers.__version__,
                        "onnxruntime": onnxruntime.__version__, "numpy": np.__version__},
        "config": {"max_frames": args.max_frames, "sampling": args.sampling,
                   "seed": args.seed, "num_beams": args.num_beams,
                   "max_new_tokens": args.max_new_tokens, "max_duration": args.max_duration,
                   "sample_limit": args.limit, "full_frame_input_required": require_full_frames},
        "samples": [],
    }
    output = run_dir / "result.json"

    def save():
        temporary = output.with_suffix(".json.part")
        temporary.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
        temporary.replace(output)

    save()
    try:
        started = time.perf_counter()
        model, device, dtype, model_info = load_translation_model(assets, source, lock, args.device, args.precision)
        report["model"] = model_info
        report["translation_model_load_seconds"] = time.perf_counter() - started
        print("Loaded ASL model:", json.dumps(model_info), flush=True)
        started = time.perf_counter()
        wholebody = load_pose_model(assets, source)
        report["pose_model_load_seconds"] = time.perf_counter() - started
        loader = load_preprocessing(source)
        save()
        for number, sample in enumerate(samples, 1):
            print(f"Sample {number}/{len(samples)}: {sample['clip_id']}", flush=True)
            item = {"clip_id": sample["clip_id"], "video_sha256": sample["sha256"],
                    "reference": sample["reference"], "status": "running",
                    "input_dataset": sample.get("dataset", "How2Sign"),
                    "source_split": sample.get("split", "not_assigned")}
            report["samples"].append(item)
            started = time.perf_counter()
            try:
                before = time.perf_counter()
                pose, info = extract_pose(assets / sample["path"], wholebody, args.max_duration,
                                          run_dir / f"sample-{number}-preview.jpg")
                item["decode_and_pose_seconds"] = time.perf_counter() - before
                item["video"] = info
                np.savez_compressed(run_dir / f"sample-{number}-pose.npz", **pose)
                if require_full_frames and len(pose["scores"]) > args.max_frames:
                    raise ValueError("Actual decoded context exceeds the full-frame budget; sampling was not attempted")
                before = time.perf_counter()
                inputs, info = preprocess_pose(pose, loader, args.max_frames, args.sampling, args.seed)
                item["preprocess_seconds"] = time.perf_counter() - before
                item["preprocessing"] = info
                before = time.perf_counter()
                prediction, tokens = translate(model, device, dtype, inputs, args.num_beams, args.max_new_tokens)
                item["generation_seconds"] = time.perf_counter() - before
                item["prediction"], item["token_ids"] = prediction, tokens
                item["status"] = "completed" if prediction else "empty_output"
                item["processing_seconds"] = time.perf_counter() - started
                item["processing_over_duration"] = item["processing_seconds"] / item["video"]["duration_seconds"]
                print(json.dumps({k: item[k] for k in ["clip_id", "reference", "prediction", "processing_seconds"]}, ensure_ascii=False), flush=True)
            except Exception as error:
                item.update(status="failed", error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
                print("Sample failed:", type(error).__name__, str(error), flush=True)
            save()
        report["status"] = "completed" if all(x["status"] == "completed" for x in report["samples"]) else "failed"
    except Exception as error:
        report.update(status="failed", error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        report["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
        save()
        print("Run report:", output, flush=True)
    return 0 if report["status"] == "completed" else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["prepare", "verify", "infer"])
    parser.add_argument("--runtime-root", type=Path, default=DEFAULT_RUNTIME)
    parser.add_argument("--asset-root", type=Path, default=DEFAULT_ASSETS,
                        help="Locked public models/videos; defaults to artifacts/stage-a inside this repository")
    parser.add_argument("--device", choices=["auto", "cpu", "mps", "cuda"], default="auto")
    parser.add_argument("--precision", choices=["float32", "bfloat16"], default="float32")
    source_group = parser.add_mutually_exclusive_group()
    source_group.add_argument("--clip", action="append", help="Locked public sample id; repeat for multiple clips")
    source_group.add_argument("--video", action="append", type=Path,
                              help="Local single-clip video; no reference or dataset identity is inferred")
    source_group.add_argument("--sample-manifest", type=Path,
                              help="Public How2Sign sample manifest, preserving full references and original splits")
    parser.add_argument("--limit", type=int, help="Run only the first N selected samples")
    parser.add_argument("--max-frames", type=int, default=256)
    parser.add_argument("--sampling", choices=["upstream", "uniform"], default="upstream")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--num-beams", type=int, default=4)
    parser.add_argument("--max-new-tokens", type=int, default=100)
    parser.add_argument("--max-duration", type=float, default=30.0)
    args = parser.parse_args(argv)
    runtime = require_external_runtime(args.runtime_root)
    assets = args.asset_root.expanduser().resolve()
    lock = read_lock()
    if args.command == "prepare":
        prepare(runtime, assets, lock)
        return 0
    if args.command == "verify":
        verify_upstream(runtime, lock)
        result = {"verified_files": len(verify_assets(assets, lock)), "asset_root": str(assets),
                  "dataset": "How2Sign", "sign_language": "ASL"}
        if args.sample_manifest:
            _, samples = read_sample_manifest(args.sample_manifest)
            result["public_manifest_samples"] = len(samples)
        print(json.dumps(result))
        return 0
    if args.max_frames < 1 or args.max_frames > MAX_FRAME_LIMIT or args.num_beams < 1 or args.max_new_tokens < 1:
        parser.error(f"Stage A requires 1–{MAX_FRAME_LIMIT} frames and positive decoding limits")
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be positive")
    return infer(args, runtime, assets, lock)


if __name__ == "__main__":
    raise SystemExit(main())
