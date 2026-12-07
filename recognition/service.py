"""Long-lived, serialized ASL inference; reuses the reproducible Stage-A adapter."""
from pathlib import Path
import logging
import time

from recognition.stage_a import DEFAULT_ASSETS, DEFAULT_RUNTIME, MAX_FRAME_LIMIT, read_lock
from recognition.unisign_adapter import (
    InferenceCancelled, configure_local_cache, extract_pose, load_pose_model,
    load_preprocessing, load_translation_model, preprocess_pose, require_external_runtime,
    sha256_file, translate, verify_assets, verify_upstream,
)

# Calibrated on signer-held-out development predictions, WLASL dev negatives
# and How2Sign sentences. Each bound clears the largest eligible false match
# on that axis; the head's own two acceptance thresholds must also pass.
AUTO_STRONG_MARGIN = 0.25
AUTO_STRONG_SIMILARITY = 0.55


def strong_expression_match(prediction):
    return prediction["decision"] == "recognized" and (
        prediction["margin"] >= AUTO_STRONG_MARGIN or prediction["similarity"] >= AUTO_STRONG_SIMILARITY
    )


class ASLEngine:
    example_only = False

    def __init__(self, runtime=DEFAULT_RUNTIME, assets=DEFAULT_ASSETS, device="cpu"):
        self.runtime = require_external_runtime(Path(runtime))
        self.assets = Path(assets).expanduser().resolve()
        self.device_name = device
        self.vocabulary_status = {"available": False, "labels": [], "revision": None}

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
        from recognition.vocabulary import BASE_FILE, HEAD_FILE, WordHead, load_encoder
        from recognition.vocabulary_release import inference_folder

        try:
            folder = inference_folder(self.runtime)
            if (folder / HEAD_FILE).is_file():
                self.word_head = WordHead.load(folder / HEAD_FILE)
                self.word_encoder = load_encoder(folder / BASE_FILE, source, self.device)
                self.vocabulary_status = {"available": True, "labels": self.word_head.metadata["labels"],
                                          "revision": sha256_file(folder / HEAD_FILE)}
        except Exception:
            logging.getLogger(__name__).exception("Could not load the optional ASL vocabulary model")

    def infer(self, clip, progress, cancelled, mode="auto"):
        if cancelled():
            raise InferenceCancelled()
        if mode not in ("auto", "sentence", "vocabulary"):
            raise ValueError("Unknown recognition mode.")
        if mode == "vocabulary" and not self.vocabulary_status["available"]:
            raise ValueError("Project vocabulary is unavailable on this computer.")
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
        started = time.perf_counter()
        frames = pose_info["frames"]
        result = None
        if mode != "sentence" and self.vocabulary_status["available"]:
            progress("recognizing", frames, frames)
            prediction = self.word_head.predict(self.word_encoder.features(inputs))
            if mode == "vocabulary" or strong_expression_match(prediction):
                result = {"model": "Uni-Sign WLASL · project vocabulary", "model_revision": self.vocabulary_status["revision"],
                          "text": prediction["text"], "decision": prediction["decision"],
                          "label_id": prediction["label_id"], "token_count": 0,
                          "warnings": [] if prediction["decision"] == "recognized" else
                                      ["No supported expression matched reliably. Try one complete sign again."]}
        if result is None:
            if cancelled():
                raise InferenceCancelled()
            progress("translating", frames, frames)
            text, tokens = translate(self.model, self.device, self.dtype, inputs, beams=4, maximum_tokens=256)
            if not text:
                raise ValueError("The model returned no text. Check the complete action and try again.")
            result = {"model": "Uni-Sign How2Sign pose-only", "model_revision": self.lock["checkpoint"]["sha256"],
                      "text": text, "decision": "translated", "label_id": None, "token_count": len(tokens),
                      "warnings": ["Machine translation: review meaning, negation, names and numbers before use."]}
        generation_seconds = time.perf_counter() - started
        if cancelled():
            raise InferenceCancelled()
        return {
            "sign_language": "ASL", "text_language": "en",
            **result, "example_only": False,
            "device": str(self.device), "frames": pose_info["frames"],
            "selected_frames": preparation["selected_frames"],
            "quality": {key: pose_info[key] for key in (
                "missing_person_frames", "multiple_person_frames", "mean_hand_score")},
            "timings": {"pose_seconds": round(pose_seconds, 3),
                        "generation_seconds": round(generation_seconds, 3)},
        }
