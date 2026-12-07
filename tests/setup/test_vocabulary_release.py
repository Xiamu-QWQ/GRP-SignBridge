from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from recognition import vocabulary_release as weights


class VocabularyReleaseTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        self.bundle = root / "bundle"
        self.runtime = root / "runtime"
        self.bundle.mkdir()
        manifest = {}
        for name in (weights.BASE, weights.HEAD):
            data = name.encode()
            (self.bundle / name).write_bytes(data)
            manifest[name] = {"size": len(data), "sha256": sha256(data).hexdigest()}
        (self.bundle / "manifest.json").write_text(json.dumps(manifest))
        self.enterContext(patch.object(weights, "BUNDLE", self.bundle))

    def test_release_installs_on_empty_runtime_and_preserves_a_custom_head_on_upgrade(self):
        revision = weights.install(self.runtime)
        self.assertEqual(weights.verify_installed(self.runtime), revision)
        active = self.runtime / "vocabulary" / weights.HEAD
        active.write_bytes(b"custom")
        weights.install(self.runtime)
        weights.install(self.runtime)
        self.assertEqual(weights.verify_installed(self.runtime), revision)
        self.assertEqual([p.read_bytes() for p in active.parent.glob("previous-*.npz")], [b"custom"])

    def test_pointer_or_corrupt_download_does_not_replace_an_installed_head(self):
        revision = weights.install(self.runtime)
        (self.bundle / weights.BASE).write_text("version https://git-lfs.github.com/spec/v1")
        with self.assertRaisesRegex(ValueError, "LFS"):
            weights.install(self.runtime)
        self.assertEqual(weights.verify_installed(self.runtime), revision)
