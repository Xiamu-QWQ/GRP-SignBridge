"""Setup safety and real-model smoke boundaries, without network or ML packages."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from recognition.readiness import pinned_requirements
from recognition.smoke import check_result, multipart, require_real_service

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("team_runtime", ROOT / "scripts" / "team_runtime.py")
runtime = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(runtime)


class TeamSetupTests(unittest.TestCase):
    def test_runtime_cannot_be_inside_clone_or_follow_symlink_into_it(self):
        with self.assertRaises(ValueError):
            runtime.external_path(ROOT / "runtime")
        with tempfile.TemporaryDirectory() as folder:
            link = Path(folder) / "link"
            try:
                link.symlink_to(ROOT, target_is_directory=True)
            except OSError:
                self.skipTest("Symlink creation unavailable")
            with self.assertRaises(ValueError):
                runtime.external_path(link / "cache")

    def test_windows_and_posix_paths_match_launchers(self):
        base = str(ROOT.parent / "runtime" / "unit-test-only")
        self.assertEqual(runtime.configuration({"SIGNBRIDGE_RUNTIME": base}, "Windows")[2], Path(base) / ".venv/Scripts/python.exe")
        self.assertEqual(runtime.configuration({"SIGNBRIDGE_RUNTIME": base}, "Darwin")[2], Path(base) / ".venv/bin/python")

    def test_wrong_or_global_interpreter_is_preserved(self):
        for details in [{"version": [3, 13], "isolated": True}, {"version": [3, 12], "isolated": False}]:
            with patch.object(runtime, "python_details", return_value=details), self.assertRaisesRegex(ValueError, "preserved"):
                runtime.check_environment_target(Path("not-executed"))

    def test_runtime_requirements_include_both_model_and_web_dependencies(self):
        pins = pinned_requirements(ROOT / "requirements-runtime.txt")
        for package, version in {"torch": "2.6.0", "transformers": "4.40.2", "fastapi": "0.162.0", "imageio-ffmpeg": "0.8.1"}.items():
            self.assertEqual(pins[package], version)
        pinned_requirements(ROOT / "recognition/requirements-stage-a-macos.lock.txt")

    def test_reference_is_not_in_smoke_request(self):
        with tempfile.TemporaryDirectory() as folder:
            video = Path(folder) / "sample.mp4"
            video.write_bytes(b"synthetic video bytes")
            body, _ = multipart({"path": str(video), "duration_seconds": 1.75, "reference": "Never send this answer"})
            self.assertNotIn(b"Never send this answer", body)
            self.assertIn(b'name="end_ms"', body)

    def test_real_check_rejects_fixtures_empty_text_and_frame_truncation(self):
        with self.assertRaises(ValueError):
            require_real_service({"api_version": "2.2.0", "sign_language": "ASL", "example_only": True})
        job = {"status": "completed", "mode": "auto", "example_only": False, "result": {
            "example_only": False, "text": "Hello.", "frames": 42, "selected_frames": 42}}
        sample = {"frames": 42, "reference": "Hello!"}
        self.assertEqual(check_result(job, sample)["text"], "Hello.")
        with self.assertRaisesRegex(ValueError, "preserve the words"):
            check_result(job, {"frames": 42, "reference": "Hello everyone."})
        for changes in [{"text": ""}, {"example_only": True}, {"selected_frames": 12}]:
            altered = json.loads(json.dumps(job))
            altered["result"].update(changes)
            with self.assertRaises(ValueError):
                check_result(altered, sample)
