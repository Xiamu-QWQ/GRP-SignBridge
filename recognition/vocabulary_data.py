"""Inputs and splits for the ASL-20 experiment. Private media stays outside Git."""
import csv
import gzip
import io
import json
from pathlib import Path
import pickle
import re
import subprocess
import tempfile

import numpy as np

from recognition.unisign_adapter import require_external_runtime, sha256_file
from recognition.vocabulary import BASE_FILE, BASE_SHA, POSE_ZIP_SHA


HF_REV = "eab251b7fe7e8521afc0e67be98add670ea40a0d"
POSE_ARCHIVE = "wlasl_pose_format.zip"
# Different glosses in dev/test. None are synonyms of a project label.
UNKNOWN_GLOSSES = {
    "dev": ("apple", "book", "cat", "chair", "computer", "dog", "door", "fish",
            "green", "jacket", "moon", "pencil", "pizza", "purple", "table", "window"),
    "test": ("airplane", "banana", "bicycle", "bird", "black", "blue", "boat", "camera",
             "car", "cheese", "cow", "horse", "orange", "paper", "rain", "tree"),
}


def prepare_assets(runtime, include_poses):
    folder = require_external_runtime(runtime) / "vocabulary"
    folder.mkdir(parents=True, exist_ok=True)
    files = {BASE_FILE: BASE_SHA}
    if include_poses:
        files[POSE_ARCHIVE] = POSE_ZIP_SHA
    for name, digest in files.items():
        dest = folder / name
        if dest.is_file() and sha256_file(dest) == digest:
            continue
        url = f"https://huggingface.co/ZechengLi19/Uni-Sign/resolve/{HF_REV}/{name}?download=true"
        with tempfile.NamedTemporaryFile(dir=folder, suffix=".part", delete=False) as stream:
            partial = Path(stream.name)
        try:
            subprocess.run(["curl", "--fail", "--location", "--silent", "--show-error",
                            "--retry", "2", "-o", str(partial), url], check=True)
            if sha256_file(partial) != digest:
                raise ValueError(f"Publisher hash mismatch for {name}")
            partial.replace(dest)
        finally:
            partial.unlink(missing_ok=True)
    return folder


class ArrayReader(pickle.Unpickler):
    """Upstream pose and label formats only require numeric arrays and plain Python data."""
    def find_class(self, module, name):
        if module in ("numpy.core.multiarray", "numpy._core.multiarray"):
            from numpy.core import multiarray
            if name in ("_reconstruct", "scalar"):
                return getattr(multiarray, name)
        if module == "numpy" and name in ("dtype", "ndarray"):
            return getattr(np, name)
        raise pickle.UnpicklingError(f"Unexpected class in upstream data: {module}.{name}")


def read_private(folder):
    folder = require_external_runtime(folder)
    with (folder / "video-index.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    labels, clips, hashes, pose_hashes, keys = {}, [], set(), set(), set()
    for row in rows:
        code, take, word = (row[k] for k in ("participant_code", "take_id", "word_id"))
        name = row["clip_id"]
        if Path(name).name != name or not re.fullmatch(r"[\w.-]+", name):
            raise ValueError("Invalid private clip identifier.")
        key = (code, word, take)
        if row["sha256"] in hashes or key in keys or not all(key):
            raise ValueError("Repeated source or recording key in private manifest.")
        if take not in {"T01", "T02", "T03"}:
            raise ValueError("Unassigned take: define a new split protocol for new recordings.")
        hashes.add(row["sha256"]); keys.add(key)
        if labels.setdefault(word, row["intended_label"]) != row["intended_label"]:
            raise ValueError("A project label has inconsistent display text.")
        pose = folder / "poses" / (Path(name).stem + ".npz")
        if not pose.is_file():
            raise FileNotFoundError(f"Missing cached RTMW pose for {name}")
        pose_digest = sha256_file(pose)
        if pose_digest in pose_hashes:
            raise ValueError("A cached pose is duplicated under different source clips.")
        pose_hashes.add(pose_digest)
        if not re.fullmatch("[a-f0-9]{64}", row["sha256"]):
            raise ValueError("Missing or invalid source SHA256.")
        if row.get("relative_path"):
            original = (folder / row["relative_path"]).resolve()
            if folder not in original.parents or sha256_file(original) != row["sha256"]:
                raise ValueError("Original video disagrees with the private manifest.")
        clips.append({"id": name, "code": code, "word": word, "take": take,
                      "split": "holdout" if take == "T03" else "development",
                      "source_sha256": row["sha256"], "pose_sha256": pose_digest,
                      "frames": int(row["decoded_frames"])})
    labels = [{"id": word, "text": labels[word]} for word in sorted(labels)]
    codes = {c["code"] for c in clips}
    if len(labels) != 20 or len(codes) != 2 or len(keys) != 3 * len(codes) * len(labels):
        raise ValueError("This experiment expects two codes × 20 expressions × three original takes.")
    return labels, clips


def public_cases(source, labels, split):
    with gzip.open(source / "data" / "WLASL" / f"labels-2000.{split}", "rb") as stream:
        index = ArrayReader(stream).load()
    word_ids = {label["text"].casefold().strip(): label["id"] for label in labels}
    counts, selected = {}, []
    for clip, info in sorted(index.items()):
        gloss = info["text"].casefold().strip()
        if split == "train":
            if gloss not in word_ids:
                continue
        elif gloss not in UNKNOWN_GLOSSES[split] or counts.get(gloss, 0) >= 4:
            continue
        counts[gloss] = counts.get(gloss, 0) + 1
        selected.append({"id": clip, "word": word_ids.get(gloss), "gloss": gloss, "split": split})
    if not selected:
        raise ValueError(f"No matching WLASL {split} poses in the pinned label index.")
    return selected


def public_pose(archive, item):
    stem = item["id"]
    member = f"{item['split']}/{stem}.pkl"
    raw = ArrayReader(io.BytesIO(archive.read(member))).load()
    start, end = int(raw.get("start", 0)), int(raw.get("end", len(raw["scores"])))
    if not 0 <= start < end <= len(raw["scores"]):
        raise ValueError(f"Invalid WLASL pose boundaries for {stem}")
    points = np.stack(raw["keypoints"][start:end]).astype(np.float32)
    scores = np.stack(raw["scores"][start:end]).astype(np.float32)
    return {"keypoints": points, "scores": scores, "timestamps_ms": np.arange(len(scores)) * 40.0}


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
