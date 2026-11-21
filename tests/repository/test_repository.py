"""Focused tests with synthetic data only; no credentials or network access."""

from __future__ import annotations

import base64
import importlib.util
from pathlib import Path
import sys
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("check_repository", ROOT / "scripts" / "check_repository.py")
assert SPEC is not None and SPEC.loader is not None
CHECKER = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = CHECKER
SPEC.loader.exec_module(CHECKER)


class PathChecks(unittest.TestCase):
    def test_research_data_video_and_weights_are_rejected(self):
        for path in ("data/raw/P01.txt", "data/processed/landmarks.csv", "assets/demo.MOV",
                     "clips/sign.webm", "models/baseline.pt", "models/export.onnx", "weights/model.h5",
                     "asl20-head.npz", "poses/clip.npz"):
            with self.subTest(path=path):
                self.assertTrue(CHECKER.check_path(path))

    def test_public_assets_and_empty_data_directories_are_allowed(self):
        for path in ("dist/assets/conversation.jpg", "dist/assets/body.woff2", "data/raw/.gitkeep",
                     "data/processed/.gitkeep", "docs/testing/README.md"):
            with self.subTest(path=path):
                self.assertEqual([], CHECKER.check_path(path))

    def test_size_limit_and_repository_boundary(self):
        self.assertEqual([], CHECKER.check_path("assets/image.jpg", CHECKER.MAX_FILE_BYTES))
        self.assertTrue(CHECKER.check_path("assets/image.jpg", CHECKER.MAX_FILE_BYTES + 1))
        self.assertTrue(CHECKER.check_path("../private.txt"))


class ContentChecks(unittest.TestCase):
    def test_recognisable_token_is_reported_without_its_value(self):
        # Synthetic mixed-character fixture, assembled to avoid resembling an
        # embedded credential in the test source itself.
        token = b"gh" + b"p_" + b"aB3dE6gH9jK2mN5pQ8sT1vW4yZ7cD0fG3iL6"
        findings = CHECKER.check_content("config.env", token)
        self.assertTrue(findings)
        self.assertNotIn(token.decode(), repr(findings))

    def test_private_key_block_is_reported_without_its_body(self):
        label = b"PRIVATE" + b" KEY"
        body = base64.b64encode(bytes(range(128)))
        content = b"-----BEGIN " + label + b"-----\n" + body + b"\n-----END " + label + b"-----"
        findings = CHECKER.check_content("private.pem", content)
        self.assertTrue(findings)
        self.assertNotIn(body.decode(), repr(findings))

    def test_placeholder_environment_and_fake_examples_are_allowed(self):
        content = (b'API_KEY="YOUR_API_KEY_HERE"\n'
                   b'ACCESS_TOKEN="replace_me_with_your_token"\n'
                   b'CLIENT_SECRET="example_only_not_a_real_secret"\n'
                   + b"gh" + b"p_" + b"A" * 36 + b"\n")
        self.assertEqual([], CHECKER.check_content(".env.example", content))

    def test_high_variety_literal_credential_assignment_is_reported(self):
        value = b"aB3dE6gH9jK2mN5pQ8sT1vW4"
        content = b'CLIENT_SECRET="' + value + b'"\n'
        self.assertTrue(CHECKER.check_content("config.py", content))

    def test_unquoted_environment_credential_is_reported(self):
        value = b"aB3dE6gH9jK2mN5pQ8sT1vW4"
        self.assertTrue(CHECKER.check_content(".env", b"CLIENT_SECRET=" + value + b"\n"))


class PublicAssetChecks(unittest.TestCase):
    def setUp(self):
        self.path = "artifacts/stage-a/assets/pose/yolox_tiny.onnx"
        self.asset = {"sha256": "a" * 64, "size": 20283006}
        self.pointer = ("version https://git-lfs.github.com/spec/v1\noid sha256:"
                        + self.asset["sha256"] + "\nsize 20283006\n").encode()

    def test_registered_public_pointer_is_allowed_but_raw_binary_is_rejected(self):
        self.assertEqual([], CHECKER.check_path(self.path, len(self.pointer), {self.path}))
        self.assertEqual([], CHECKER.check_lfs_pointer(self.path, self.pointer, self.asset))
        self.assertTrue(CHECKER.check_lfs_pointer(self.path, b"raw binary", self.asset))

    def test_wrong_hash_or_size_is_rejected(self):
        self.assertTrue(CHECKER.check_lfs_pointer(self.path, self.pointer.replace(b"a" * 64, b"b" * 64), self.asset))
        self.assertTrue(CHECKER.check_lfs_pointer(self.path, self.pointer.replace(b"20283006", b"12"), self.asset))

    def test_registration_does_not_allow_other_footage_or_private_data(self):
        self.assertTrue(CHECKER.check_path("artifacts/stage-a/samples/participant.mp4", 100, {self.path}))
        self.assertTrue(CHECKER.check_path("data/raw/participant.mp4", 100, {"data/raw/participant.mp4"}))

    def test_registry_cannot_escape_public_bundle(self):
        import json
        registry = {"dataset": "How2Sign", "sign_language": "ASL", "derived": [],
                    "downloads": [dict(self.asset, path="../private.mp4", git_lfs=True)]}
        with self.assertRaises(CHECKER.RepositoryError):
            CHECKER.public_lfs_assets(json.dumps(registry).encode())

    def test_daily_collection_is_limited_to_its_registered_prefix(self):
        import json
        registry = {"dataset": "How2Sign", "sign_language": "ASL", "derived": [],
                    "downloads": [dict(self.asset, path="samples/public.mp4", git_lfs=True)]}
        prefix = "data/public/how2sign-daily/"
        assets = CHECKER.public_lfs_assets(json.dumps(registry).encode(), prefix)
        self.assertEqual(set(assets), {prefix + "samples/public.mp4"})
        self.assertTrue(CHECKER.check_path(prefix + "samples/participant.mp4", 100, set(assets)))

    def test_root_sample_folder_allows_only_explicit_flat_mp4_entries(self):
        import json
        registry = {"dataset": "How2Sign", "sign_language": "ASL", "derived": [],
                    "downloads": [dict(self.asset, path="Thank you very much.mp4", git_lfs=True)]}
        assets = CHECKER.public_lfs_assets(json.dumps(registry).encode(), "test_videoSample/")
        self.assertEqual(set(assets), {"test_videoSample/Thank you very much.mp4"})
        self.assertTrue(CHECKER.check_path("test_videoSample/private.mp4", 100, set(assets)))
        for invalid in ["../private.mp4", "raw/private.mp4", "/private.mp4", "weights.pth"]:
            registry["downloads"][0]["path"] = invalid
            with self.subTest(path=invalid), self.assertRaises(CHECKER.RepositoryError):
                CHECKER.public_lfs_assets(json.dumps(registry).encode(), "test_videoSample/")

    def test_context_sources_require_registered_lfs_pointers(self):
        import json
        prefix = "data/public/how2sign-context/"
        item = dict(self.asset, path="samples/full_sources/public.mp4", git_lfs=True)
        registry = {"dataset": "How2Sign", "sign_language": "ASL", "downloads": [item], "derived": []}
        assets = CHECKER.public_lfs_assets(json.dumps(registry).encode(), prefix)
        path = prefix + item["path"]
        self.assertEqual([], CHECKER.check_path(path, len(self.pointer), set(assets)))
        self.assertEqual([], CHECKER.check_lfs_pointer(path, self.pointer, item))
        self.assertTrue(CHECKER.check_path(prefix + "samples/private.mp4", 100, set(assets)))


class MarkdownChecks(unittest.TestCase):
    def setUp(self):
        self.paths = {"README.md", "docs/guide.md", "docs/My Guide.md", "docs/part(1).md",
                      "docs/testing/README.md", "dist/assets/conversation.jpg"}

    def test_existing_files_directories_encoded_spaces_and_images(self):
        content = (b"[Guide](docs/guide.md#intro) [Tests](docs/testing/)\n"
                   b"[Spaces](docs/My%20Guide.md) [Angle](<docs/My Guide.md>)\n"
                   b"[Title](docs/guide.md \"Read this\") [Parens](docs/part(1).md)\n"
                   b"![Image](dist/assets/conversation.jpg)\n"
                   b"[Reference][guide]\n[guide]: docs/guide.md \"Guide\"\n")
        self.assertEqual([], CHECKER.check_markdown_links("README.md", content, self.paths))

    def test_nested_relative_link_and_root_directory(self):
        self.assertEqual([], CHECKER.check_markdown_links(
            "docs/guide.md", b"[Home](../README.md) [Root](../)", self.paths))

    def test_missing_inline_and_reference_links_are_reported(self):
        content = b"[Missing](docs/missing.md)\n[missing]: docs/absent.md\n"
        findings = CHECKER.check_markdown_links("README.md", content, self.paths)
        self.assertEqual(2, len(findings))
        self.assertEqual([1, 2], [finding.line for finding in findings])

    def test_external_anchors_and_code_examples_are_ignored(self):
        content = (b"[Web](https://example.org/missing) [Mail](mailto:team@example.org)\n"
                   b"[Anchor](#section) [CDN](//example.org/file)\n"
                   b"`[Inline example](not-a-file.md)`\n"
                   b"```md\n[Example](also-missing.md)\n```\n")
        self.assertEqual([], CHECKER.check_markdown_links("README.md", content, self.paths))

    def test_worktree_only_target_does_not_count_as_indexed(self):
        self.assertTrue(CHECKER.check_markdown_links(
            "README.md", b"[Untracked](local-note.md)", self.paths))


class IndexChecks(unittest.TestCase):
    def test_checks_indexed_blobs_including_paths_with_spaces(self):
        contents = {"README.md": b"[Guide](docs/My%20Guide.md)", "docs/My Guide.md": b"# Guide\n"}
        calls = []

        def indexed_git(root, *arguments):
            calls.append(arguments)
            if arguments == ("ls-files", "-z", "--cached"):
                return b"README.md\x00docs/My Guide.md\x00"
            path = arguments[-1][1:]
            if arguments[:2] == ("cat-file", "-s"):
                return str(len(contents[path])).encode()
            if arguments[:2] == ("cat-file", "blob"):
                return contents[path]
            self.fail("unexpected Git operation")

        with patch.object(CHECKER, "_git", side_effect=indexed_git):
            self.assertEqual([], CHECKER.check_repository(ROOT))
        self.assertIn(("cat-file", "blob", ":docs/My Guide.md"), calls)

    def test_oversized_blob_is_rejected_without_loading_its_content(self):
        calls = []

        def indexed_git(root, *arguments):
            calls.append(arguments)
            if arguments[0] == "ls-files":
                return b"large.bin\x00"
            if arguments[:2] == ("cat-file", "-s"):
                return str(CHECKER.MAX_FILE_BYTES + 1).encode()
            self.fail("oversized content must not be loaded")

        with patch.object(CHECKER, "_git", side_effect=indexed_git):
            findings = CHECKER.check_repository(ROOT)
        self.assertEqual(1, len(findings))
        self.assertFalse(any(call[:2] == ("cat-file", "blob") for call in calls))


if __name__ == "__main__":
    unittest.main()
