"""Boundary, provenance and language invariants for the real inference adapter."""

from pathlib import Path
from importlib.util import find_spec
import hashlib
import json
import tempfile
import unittest
from unittest.mock import patch

from recognition.unisign_adapter import read_sample_manifest, require_external_runtime, sample_indices, validate_identity, verify_assets


class StageAInvariants(unittest.TestCase):
    def test_uniform_sampling_preserves_entire_time_span(self):
        selected = sample_indices(901, 256, "uniform", 42)
        self.assertEqual((selected[0], selected[-1]), (0, 900))
        self.assertEqual(len(set(selected)), 256)
        self.assertTrue(all(a < b for a, b in zip(selected, selected[1:])))

    def test_short_clip_is_not_repeated_or_truncated(self):
        self.assertEqual(sample_indices(5, 256, "upstream", 42), [0, 1, 2, 3, 4])

    def test_long_upstream_sampling_is_reproducible_and_ordered(self):
        first = sample_indices(900, 256, "upstream", 42)
        self.assertEqual(first, sample_indices(900, 256, "upstream", 42))
        self.assertNotEqual(first, sample_indices(900, 256, "upstream", 43))
        self.assertEqual(first, sorted(set(first)))

    def test_no_frames_is_rejected(self):
        with self.assertRaises(ValueError):
            sample_indices(0, 256, "uniform", 42)

    def test_other_sign_language_checkpoint_is_rejected(self):
        for change in ({"dataset": "CSL_Daily"}, {"sign_language": "ISL"},
                       {"checkpoint": {"path": "csl_daily_pose_only_slt.pth"}}):
            lock = {"dataset": "How2Sign", "sign_language": "ASL",
                    "checkpoint": {"path": "how2sign_pose_only_slt.pth"}}
            lock.update(change)
            with self.assertRaises(ValueError):
                validate_identity(lock)

    def test_mutable_runtime_cannot_be_written_inside_code_repository(self):
        repository = Path(__file__).resolve().parents[2]
        with self.assertRaises(ValueError):
            require_external_runtime(repository / "models")

    def test_extracted_model_is_sufficient_without_download_archive(self):
        with tempfile.TemporaryDirectory() as folder:
            assets = Path(folder)
            payload = b"synthetic model for integrity test"
            (assets / "pose.onnx").write_bytes(payload)
            lock = {"downloads": [{"path": "archive.zip", "optional_after_extract": True}],
                    "derived": [{"path": "pose.onnx", "size": len(payload),
                                 "sha256": hashlib.sha256(payload).hexdigest()}]}
            self.assertEqual(len(verify_assets(assets, lock)), 1)
            (assets / "pose.onnx").unlink()
            with self.assertRaises(FileNotFoundError):
                verify_assets(assets, lock)


class PublicManifestBoundary(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.video = self.root / "samples" / "synthetic.mp4"
        self.video.parent.mkdir()
        self.video.write_bytes(b"synthetic bytes, not a real video")
        self.manifest = self.root / "manifest.json"
        self.document = {
            "dataset": "How2Sign", "sign_language": "ASL",
            "samples": [{"clip_id": "synthetic", "path": "samples/synthetic.mp4",
                         "reference": "The full original reference, with extra words.",
                         "target_prompt": "Hello.", "split": "train",
                         "sha256": hashlib.sha256(self.video.read_bytes()).hexdigest(),
                         "size": self.video.stat().st_size}],
        }
        self.write()

    def write(self):
        self.manifest.write_text(json.dumps(self.document))

    def test_original_reference_is_preserved_instead_of_target_prompt(self):
        _, samples = read_sample_manifest(self.manifest)
        self.assertEqual(samples[0]["reference"], "The full original reference, with extra words.")
        self.assertEqual(samples[0]["path"], str(self.video.resolve()))

    def test_modified_video_is_rejected(self):
        self.video.write_bytes(b"modified payload")
        with self.assertRaisesRegex(ValueError, "integrity"):
            read_sample_manifest(self.manifest)

    def test_manifest_cannot_escape_bundle(self):
        self.document["samples"][0]["path"] = "../private.mp4"
        self.write()
        with self.assertRaisesRegex(ValueError, "leaves"):
            read_sample_manifest(self.manifest)

    def test_other_sign_language_is_rejected(self):
        self.document["sign_language"] = "DGS"
        self.write()
        with self.assertRaisesRegex(ValueError, "How2Sign ASL"):
            read_sample_manifest(self.manifest)

    def test_original_test_split_is_not_relabelled_as_training(self):
        self.document["samples"][0]["split"] = "test"
        self.write()
        _, samples = read_sample_manifest(self.manifest)
        self.assertEqual(samples[0]["split"], "test")


class ContextFrameBudget(unittest.TestCase):
    def test_full_frame_counts_support_both_published_manifest_shapes(self):
        from recognition.stage_a import full_frame_counts
        self.assertEqual(full_frame_counts([{"video": {"frames": 611}}, {"frames": 42}]), [611, 42])
        for samples in [[], [{}], [{"frames": True}], [{"frames": 0}]]:
            with self.subTest(samples=samples), self.assertRaises(ValueError):
                full_frame_counts(samples)

    def test_context_cli_accepts_1024_and_preserves_all_611_frames(self):
        from recognition.stage_a import main
        with patch("recognition.stage_a.infer", return_value=0) as infer:
            self.assertEqual(main(["infer", "--max-frames", "1024"]), 0)
        budget = infer.call_args.args[0].max_frames
        self.assertEqual(budget, 1024)
        self.assertEqual(sample_indices(611, budget, "upstream", 42), list(range(611)))


@unittest.skipUnless(find_spec("torch") and find_spec("numpy"), "Install the stage-A inference dependencies")
class PoseQualityBoundary(unittest.TestCase):
    def data(self):
        import numpy as np
        return {"keypoints": np.zeros((2, 1, 133, 2)), "scores": np.zeros((2, 1, 133)),
                "timestamps_ms": np.array([0.0, 40.0])}

    def loader(self, body_present, left_present, right_present):
        import torch
        def load(_points, _scores, force_ok):
            parts = {"body": torch.zeros(2, 9, 3), "left": torch.zeros(2, 21, 3),
                     "right": torch.zeros(2, 21, 3), "face_all": torch.zeros(2, 18, 3)}
            for name, present in [("body", body_present), ("left", left_present), ("right", right_present)]:
                if present:
                    parts[name][..., 2] = 0.9
            return parts
        return load

    def test_all_missing_body_and_hands_cannot_reach_generation(self):
        from recognition.unisign_adapter import preprocess_pose
        with self.assertRaisesRegex(ValueError, "generation was not attempted"):
            preprocess_pose(self.data(), self.loader(False, False, False), 256, "upstream", 42)

    def test_one_visible_static_hand_remains_a_valid_input(self):
        from recognition.unisign_adapter import preprocess_pose
        inputs, info = preprocess_pose(self.data(), self.loader(True, True, False), 256, "upstream", 42)
        self.assertEqual(info["selected_frames"], 2)
        self.assertEqual(tuple(inputs["left"].shape), (1, 2, 21, 3))


if __name__ == "__main__":
    unittest.main()
