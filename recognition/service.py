"""Long-lived, serialized ASL inference; reuses the reproducible Stage-A adapter."""
from pathlib import Path
import time

from recognition.stage_a import DEFAULT_ASSETS, DEFAULT_RUNTIME, MAX_FRAME_LIMIT, read_lock
from recognition.unisign_adapter import (
    InferenceCancelled, configure_local_cache, extract_pose, load_pose_model,
    load_preprocessing, load_translation_model, preprocess_pose, require_external_runtime,
    translate, verify_assets, verify_upstream,
)


class ASLEngine:
    example_only = False

    def __init__(self, runtime=DEFAULT_RUNTIME, assets=DEFAULT_ASSETS, device="cpu"):
        self.runtime = require_external_runtime(Path(runtime))
        self.assets = Path(assets).expanduser().resolve()
        self.device_name = device

    def warmup(self):
        configure_local_cache(self.runtime)
        self.lock = read_lock()
        source = verify_upstream(self.runtime, self.lock)
        verify_assets(self.assets, self.lock, samples=[])
        self.loader = load_preprocessing(source)
        self.pose = load_pose_model(self.assets, source)
        self.model, self.device, self.dtype, self.info = load_translation_model(
            self.assets, source, self.lock, self.device_name, "float32",
        )

    def infer(self, clip, progress, cancelled):
        if cancelled():
            raise InferenceCancelled()
        started = time.perf_counter()
        progress("extracting", 0, None)
        data, pose_info = extract_pose(
            clip, self.pose, maximum_duration=30.1, preview=None,
            progress=lambda done, total: progress("extracting", done, total), cancelled=cancelled,
        )
        if len(data["scores"]) > MAX_FRAME_LIMIT:
            raise ValueError("Select a shorter clip: the full-frame input exceeds 1,024 frames.")
        inputs, preparation = preprocess_pose(data, self.loader, MAX_FRAME_LIMIT, "uniform", 42)
        pose_seconds = time.perf_counter() - started
        if cancelled():
            raise InferenceCancelled()
        progress("translating", pose_info["frames"], pose_info["frames"])
        started = time.perf_counter()
        text, tokens = translate(self.model, self.device, self.dtype, inputs, beams=4, maximum_tokens=256)
        generation_seconds = time.perf_counter() - started
        if cancelled():
            raise InferenceCancelled()
        if not text:
            raise ValueError("The model returned no text. Check the complete action and try again.")
        return {
            "text": text, "sign_language": "ASL", "text_language": "en",
            "model": "Uni-Sign How2Sign pose-only", "example_only": False,
            "device": str(self.device), "frames": pose_info["frames"],
            "selected_frames": preparation["selected_frames"], "token_count": len(tokens),
            "quality": {key: pose_info[key] for key in (
                "missing_person_frames", "multiple_person_frames", "mean_hand_score")},
            "timings": {"pose_seconds": round(pose_seconds, 3),
                        "generation_seconds": round(generation_seconds, 3)},
            "warnings": ["Machine translation: review meaning, negation, names and numbers before use."],
        }
