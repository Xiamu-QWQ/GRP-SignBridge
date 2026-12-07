"""Local inference adapter for a pinned, external Uni-Sign checkout.

The upstream model and preprocessing functions remain in that checkout. This
module supplies device handling, bounded video decoding and reproducible logs.
Source and checkpoint identities are locked in configs/stage-a-assets.json.
"""

from __future__ import annotations

import argparse
import ast
import contextlib
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time
import types


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def sample_indices(length: int, maximum: int, method: str, seed: int) -> list[int]:
    if length < 1 or maximum < 1:
        raise ValueError("A video and its frame limit must contain at least one frame")
    if length <= maximum:
        return list(range(length))
    if method == "upstream":
        return sorted(random.Random(seed).sample(range(length), maximum))
    if method == "uniform":
        if maximum == 1:
            return [(length - 1) // 2]
        return [i * (length - 1) // (maximum - 1) for i in range(maximum)]
    raise ValueError("Unknown sampling method")


def require_external_runtime(runtime: Path) -> Path:
    runtime = runtime.expanduser().resolve()
    repository = Path(__file__).resolve().parents[1]
    if runtime == repository or repository in runtime.parents:
        raise ValueError("Keep the virtual environment, upstream checkout, caches and mutable run outputs outside the code repository; use --asset-root for public assets")
    return runtime


def configure_local_cache(runtime: Path) -> None:
    # Never repurpose HOME or change the user's global Hugging Face cache.
    os.environ["HF_HOME"] = str(runtime / "assets" / "hf-cache")
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    os.environ["TOKENIZERS_PARALLELISM"] = "false"


def validate_identity(lock: dict) -> None:
    if lock.get("dataset") != "How2Sign" or lock.get("sign_language") != "ASL":
        raise ValueError("Stage A is locked to the How2Sign American Sign Language task")
    if Path(lock["checkpoint"]["path"]).name != "how2sign_pose_only_slt.pth":
        raise ValueError("Expected the How2Sign pose-only SLT checkpoint")


def read_sample_manifest(manifest: Path) -> tuple[dict, list[dict]]:
    """Read an explicitly chosen public ASL collection without changing labels."""
    manifest = manifest.expanduser().resolve()
    document = json.loads(manifest.read_text())
    if document.get("dataset") != "How2Sign" or document.get("sign_language") != "ASL":
        raise ValueError("The public sample manifest must identify How2Sign ASL")
    records = document.get("samples")
    if not isinstance(records, list) or not records:
        raise ValueError("The sample manifest contains no samples")
    samples, identifiers = [], set()
    for record in records:
        identifier = record["clip_id"]
        if not isinstance(identifier, str) or not identifier or identifier in identifiers:
            raise ValueError("Sample identifiers must be nonempty and unique")
        identifiers.add(identifier)
        relative = Path(record["path"])
        video = (manifest.parent / relative).resolve()
        if relative.is_absolute() or manifest.parent not in video.parents:
            raise ValueError("A public sample path leaves its manifest directory")
        if record.get("split") not in {"train", "val", "validation", "test"}:
            raise ValueError("Each public sample must preserve its dataset split")
        if not isinstance(record.get("reference"), str) or not record["reference"].strip():
            raise ValueError("Each sample needs its original full reference sentence")
        if not video.is_file():
            raise FileNotFoundError(f"Missing public sample: {record['path']}")
        if video.stat().st_size != record["size"] or sha256_file(video) != record["sha256"]:
            raise ValueError(f"Public sample integrity check failed: {record['path']}")
        samples.append(dict(record, path=str(video), dataset="How2Sign"))
    return document, samples


def verify_upstream(runtime: Path, lock: dict) -> Path:
    source = runtime / "upstream" / "Uni-Sign"
    result = subprocess.run(
        ["git", "-C", str(source), "rev-parse", "HEAD"],
        capture_output=True, text=True, check=True,
    )
    if result.stdout.strip() != lock["upstream"]["commit"]:
        raise ValueError("The external Uni-Sign checkout does not match the locked commit")
    result = subprocess.run(["git", "-C", str(source), "diff", "--quiet", "HEAD"])
    if result.returncode:
        raise ValueError("The upstream checkout has tracked modifications; preserve and review them")
    return source


def verify_assets(assets: Path, lock: dict, samples: list[dict] | None = None) -> list[dict]:
    assets = assets.resolve()
    checked = []
    items = list(lock["downloads"]) + list(lock["derived"])
    allowed_samples = None if samples is None else {item["path"] for item in samples}
    for item in items:
        if item["path"].startswith("samples/") and allowed_samples is not None:
            if item["path"] not in allowed_samples:
                continue
        path = (assets / item["path"]).resolve()
        if assets not in path.parents:
            raise ValueError("Asset destination leaves the asset directory")
        if not path.exists() and item.get("optional_after_extract"):
            continue  # Extracted ONNX files below remain mandatory and hash-checked.
        if not path.is_file():
            raise FileNotFoundError(f"Missing {item['path']}; run prepare first")
        actual = sha256_file(path)
        if path.stat().st_size != item["size"] or actual != item["sha256"]:
            raise ValueError(f"Asset integrity check failed: {item['path']}")
        checked.append({"path": item["path"], "sha256": actual, "size": item["size"]})
    return checked


def load_preprocessing(source: Path):
    """Compile only two original data functions, avoiding CUDA training imports."""
    import numpy as np
    import torch

    path = source / "datasets.py"
    tree = ast.parse(path.read_text(), filename=str(path))
    names = {"load_part_kp", "crop_scale"}
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
    if {node.name for node in functions} != names:
        raise ValueError("Pinned upstream preprocessing definitions are missing")
    namespace = {"np": np, "torch": torch, "copy": copy}
    module = ast.Module(body=functions, type_ignores=[])
    exec(compile(module, str(path), "exec"), namespace)
    return namespace["load_part_kp"]


def load_translation_model(assets: Path, source: Path, lock: dict, device_name: str, precision: str):
    import numpy as np
    import torch
    from transformers import MT5Config, MT5ForConditionalGeneration

    torch.manual_seed(42)
    np.random.seed(42)
    torch.set_num_threads(4)
    if device_name == "auto":
        device_name = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
    if device_name == "mps" and not torch.backends.mps.is_available():
        raise RuntimeError("MPS is not available in this process; select cpu or grant normal GPU access")
    if device_name == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA is not available on this computer")
    device = torch.device(device_name)
    dtype = {"float32": torch.float32, "bfloat16": torch.bfloat16}[precision]
    mt5_path = assets / "assets" / "mt5-base"
    config = MT5Config.from_pretrained(mt5_path, local_files_only=True)

    checkpoint_path = assets / lock["checkpoint"]["path"]
    # The official file's provider SHA256 was checked before this safe load.
    with torch.serialization.safe_globals([argparse.Namespace]):
        checkpoint = torch.load(checkpoint_path, map_location="cpu", mmap=True, weights_only=True)
    state = checkpoint["model"]
    if "mt5_model.shared.weight" not in state:
        raise ValueError("Task checkpoint does not contain its mT5 weights")

    temporary_config = types.ModuleType("config")
    temporary_config.mt5_path = str(mt5_path)
    previous_config = sys.modules.get("config")
    sys.modules["config"] = temporary_config
    sys.path.insert(0, str(source))
    try:
        spec = importlib.util.spec_from_file_location("signbridge_external_unisign", source / "models.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        class ConfigurationOnlyMT5:
            @staticmethod
            def from_pretrained(_path):
                return MT5ForConditionalGeneration(config)

        # The full ASL task checkpoint supplies every parameter. Constructing
        # from config avoids downloading/loading a redundant 2.33 GB base file.
        module.MT5ForConditionalGeneration = ConfigurationOnlyMT5
        arguments = argparse.Namespace(
            dataset="How2Sign", rgb_support=False, hidden_dim=256, label_smoothing=0.2,
        )
        with torch.device("meta"):
            model = module.Uni_Sign(arguments)
        incompatible = model.load_state_dict(state, strict=True, assign=True)
        model.mt5_model.tie_weights()
    finally:
        sys.path.remove(str(source))
        if previous_config is None:
            sys.modules.pop("config", None)
        else:
            sys.modules["config"] = previous_config

    if any(t.device.type == "meta" for t in list(model.parameters()) + list(model.buffers())):
        raise ValueError("Some model tensors were not restored from the checkpoint")
    model.maybe_autocast = lambda *args, **kwargs: contextlib.nullcontext()
    model = model.to(device=device, dtype=dtype).eval()
    if device.type == "mps":
        torch.mps.synchronize()
    information = {
        "dataset": "How2Sign", "language": model.lang, "device": str(device),
        "precision": precision, "strict_checkpoint_loading": True,
        "checkpoint_keys": len(state), "missing_keys": incompatible.missing_keys,
        "unexpected_keys": incompatible.unexpected_keys,
        "mt5_initialization": "config_only_then_full_task_checkpoint_strict_load",
        "upstream_autocast": "disabled_cuda_autocast_for_explicit_device_dtype",
    }
    return model, device, dtype, information


def load_pose_model(assets: Path, source: Path):
    library = source / "demo" / "rtmlib-main"
    sys.path.insert(0, str(library))
    from rtmlib import Wholebody

    wholebody = Wholebody(
        det=str(assets / "assets" / "pose" / "yolox_tiny.onnx"),
        det_input_size=(416, 416),
        pose=str(assets / "assets" / "pose" / "rtmw_lightweight.onnx"),
        pose_input_size=(192, 256), to_openpose=False,
        backend="onnxruntime", device="cpu",
    )
    return wholebody


class InferenceCancelled(Exception):
    """Cooperative cancellation between decoded frames (no partial translation)."""


def extract_pose(video: Path, wholebody, maximum_duration: float, preview: Path | None,
                 *, progress=None, cancelled=None):
    import cv2
    import numpy as np

    capture = cv2.VideoCapture(str(video))
    if not capture.isOpened():
        raise ValueError("Input video could not be decoded")
    fps = float(capture.get(cv2.CAP_PROP_FPS))
    if not np.isfinite(fps) or fps <= 0:
        capture.release()
        raise ValueError("Input video has no usable frame rate")
    count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
    if count > 0 and count / fps > maximum_duration:
        capture.release()
        raise ValueError("Video exceeds this single-clip stage-A duration limit")
    keypoints, scores, timestamps = [], [], []
    missing, multiple = 0, 0
    best_score, best_frame = -1.0, None
    index = 0
    try:
        while True:
            if cancelled is not None and cancelled():
                raise InferenceCancelled()
            ok, frame = capture.read()
            if not ok:
                break
            if index / fps > maximum_duration:
                raise ValueError("Decoded video exceeds the duration limit")
            height, width = frame.shape[:2]
            points, confidence = wholebody(frame)
            if len(points) != 1:
                missing += int(len(points) == 0)
                multiple += int(len(points) > 1)
                points = np.zeros((1, 133, 2), dtype=np.float32)
                confidence = np.zeros((1, 133), dtype=np.float32)
            if points.shape != (1, 133, 2) or confidence.shape != (1, 133):
                raise ValueError("Extractor did not return the expected COCO-WholeBody-133 layout")
            normalized = (points / np.array([width, height], dtype=np.float32)).astype(np.float32)
            keypoints.append(normalized)
            scores.append(confidence.astype(np.float32))
            stamp = float(capture.get(cv2.CAP_PROP_POS_MSEC))
            timestamps.append(stamp if np.isfinite(stamp) else index * 1000.0 / fps)
            quality = float(confidence[0, 91:133].mean())
            if quality > best_score:
                best_score = quality
                best_frame = frame.copy()
            index += 1
            if progress is not None and (index % 8 == 0 or index == count):
                progress(index, count)
            if index % 60 == 0:
                print(f"  pose frames {index}/{count or '?'}", flush=True)
    finally:
        capture.release()
    if not keypoints:
        raise ValueError("Video contains no decoded frames")
    if missing + multiple > len(keypoints) / 2:
        raise ValueError("More than half the frames lack a single identifiable signer")
    if preview is not None and best_frame is not None:
        preview.parent.mkdir(parents=True, exist_ok=True)
        if not cv2.imwrite(str(preview), best_frame):
            raise OSError("Could not save the local diagnostic preview")
    data = {
        "keypoints": np.stack(keypoints), "scores": np.stack(scores),
        "timestamps_ms": np.asarray(timestamps, dtype=np.float64),
    }
    info = {
        "frames": len(keypoints), "fps": fps, "duration_seconds": len(keypoints) / fps,
        "missing_person_frames": missing, "multiple_person_frames": multiple,
        "mean_hand_score": float(data["scores"][:, :, 91:133].mean()),
        "pose_provider": "CPUExecutionProvider", "layout": "COCO-WholeBody-133",
    }
    return data, info


def preprocess_pose(data, loader, maximum_frames: int, sampling: str, seed: int):
    import numpy as np
    import torch

    indices = sample_indices(len(data["scores"]), maximum_frames, sampling, seed)
    parts = loader(data["keypoints"][indices], data["scores"][indices], force_ok=True)
    body_present = bool(torch.any(parts["body"][..., 2] > 0))
    hand_present = any(bool(torch.any(parts[side][..., 2] > 0)) for side in ("left", "right"))
    if not body_present or not hand_present:
        raise ValueError("Insufficient body/hand observations; generation was not attempted")
    inputs = {name: tensor.unsqueeze(0) for name, tensor in parts.items()}
    inputs["attention_mask"] = torch.ones((1, len(indices)), dtype=torch.long)
    inputs["name_batch"] = ["stage_a_public_sample"]
    inputs["src_length_batch"] = torch.tensor([len(indices)], dtype=torch.long)
    return inputs, {
        "selected_frames": len(indices), "indices": indices, "sampling": sampling,
        "seed": seed, "part_shapes": {k: list(v.shape) for k, v in parts.items()},
        "timestamps_ms": np.asarray(data["timestamps_ms"])[indices].tolist(),
    }


def translate(model, device, dtype, inputs, beams: int, maximum_tokens: int):
    import torch

    prepared = {}
    for name, value in inputs.items():
        if isinstance(value, torch.Tensor):
            prepared[name] = value.to(device=device, dtype=dtype if value.is_floating_point() else value.dtype)
        else:
            prepared[name] = value
    with torch.inference_mode():
        features = model(prepared, {"gt_sentence": [""]})
        tokens = model.generate(features, max_new_tokens=maximum_tokens, num_beams=beams)
        if device.type == "mps":
            torch.mps.synchronize()
        elif device.type == "cuda":
            torch.cuda.synchronize()
    text = model.mt5_tokenizer.batch_decode(tokens.cpu(), skip_special_tokens=True)[0]
    return text.strip(), tokens.cpu().tolist()[0]
