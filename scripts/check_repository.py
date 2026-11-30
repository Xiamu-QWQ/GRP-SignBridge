#!/usr/bin/env python3
"""Lightweight checks for indexed files; this is not a complete security scan.

Run ``python3 scripts/check_repository.py`` before committing. Only the Git
index is inspected, so results describe what would be committed, not unstaged
working-tree changes. Uses Python 3.11+ and the standard library only.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
from pathlib import Path, PurePosixPath
import posixpath
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit


MAX_FILE_BYTES = 10 * 1024 * 1024
VIDEO_SUFFIXES = frozenset(
    {".mp4", ".mov", ".webm", ".avi", ".mkv", ".m4v", ".mpeg", ".mpg",
     ".wmv", ".mts", ".m2ts", ".3gp", ".ogv"}
)
MODEL_SUFFIXES = frozenset(
    {".pt", ".pth", ".onnx", ".h5", ".hdf5", ".ckpt", ".safetensors", ".tflite", ".npz"}
)


@dataclass(frozen=True)
class Finding:
    path: str
    message: str
    line: int | None = None


class RepositoryError(RuntimeError):
    """The index could not be inspected reliably."""


def check_path(path: str, size: int = 0, public_lfs_paths: set[str] | None = None) -> list[Finding]:
    """Check a repository-relative path and its indexed blob size."""
    findings: list[Finding] = []
    item = PurePosixPath(path)
    parts = tuple(part.lower() for part in item.parts)
    if item.is_absolute() or ".." in item.parts:
        findings.append(Finding(path, "path must stay inside the repository"))
    if parts[:2] in {("data", "raw"), ("data", "processed")} and item.name != ".gitkeep":
        findings.append(Finding(path, "research data belongs in approved restricted storage; keep only .gitkeep here"))
    registered = path in (public_lfs_paths or set())
    if item.suffix.lower() in VIDEO_SUFFIXES and not registered:
        findings.append(Finding(path, "video files require approved storage outside this repository"))
    if item.suffix.lower() in MODEL_SUFFIXES and not registered:
        findings.append(Finding(path, "model weights require approved storage outside this repository"))
    if size > MAX_FILE_BYTES:
        findings.append(Finding(path, "file exceeds 10 MiB; arrange approved storage instead of committing it"))
    return findings


ASSET_LOCK = "recognition/configs/stage-a-assets.json"
PUBLIC_BUNDLE = "artifacts/stage-a/"
VOCABULARY_REGISTRY = "artifacts/vocabulary/manifest.json"
PUBLIC_REGISTRIES = {
    ASSET_LOCK: PUBLIC_BUNDLE,
    "data/public/how2sign-daily/manifest.json": "data/public/how2sign-daily/",
    "data/public/how2sign-context/manifest.json": "data/public/how2sign-context/",
    "test_videoSample/manifest.json": "test_videoSample/",
}
_LFS_POINTER = re.compile(
    rb"version https://git-lfs.github.com/spec/v1\noid sha256:([0-9a-f]{64})\nsize ([1-9][0-9]*)\n"
)


def public_lfs_assets(content: bytes, bundle: str = PUBLIC_BUNDLE) -> dict[str, dict]:
    """Only explicitly registered public ASL binaries may enter the index."""
    try:
        lock = json.loads(content)
        if lock["dataset"] != "How2Sign" or lock["sign_language"] != "ASL":
            raise ValueError("expected How2Sign ASL assets")
        result = {}
        for item in lock["downloads"] + lock["derived"]:
            if not item.get("git_lfs"):
                continue
            path = PurePosixPath(item["path"])
            allowed_location = (len(path.parts) == 1 and path.suffix == ".mp4") if bundle == "test_videoSample/" else path.parts[0] in {"assets", "samples"}
            if path.is_absolute() or ".." in path.parts or not allowed_location:
                raise ValueError("invalid public asset path")
            if not re.fullmatch("[0-9a-f]{64}", item["sha256"]) or not isinstance(item["size"], int) or item["size"] < 1:
                raise ValueError("invalid public asset identity")
            result[bundle + str(path)] = item
        return result
    except (ValueError, KeyError, TypeError, IndexError) as error:
        raise RepositoryError("invalid public ASL asset registry") from error


def check_lfs_pointer(path: str, content: bytes, asset: dict) -> list[Finding]:
    match = _LFS_POINTER.fullmatch(content)
    if not match:
        return [Finding(path, "registered public binary must be a Git LFS pointer in the index; install Git LFS before git add")]
    if match[1].decode() != asset["sha256"] or int(match[2]) != asset["size"]:
        return [Finding(path, "Git LFS pointer does not match the public asset SHA256/size registry")]
    return []


# Recognisable provider prefixes and credential assignments only. Broad entropy
# scans would produce excessive false positives in assets, hashes and templates.
_TOKEN = re.compile(
    rb"(?<![A-Za-z0-9_])(?:gh[pousr]_[A-Za-z0-9]{36,255}"
    rb"|github_pat_[A-Za-z0-9_]{50,255}"
    rb"|(?:AKIA|ASIA)[A-Z0-9]{16}"
    rb"|xox[baprs]-[A-Za-z0-9-]{20,255}"
    rb"|sk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{32,255})(?![A-Za-z0-9_])"
)
_ASSIGNMENT = re.compile(
    rb"(?i)\b(?:api[_-]?key|api[_-]?token|access[_-]?token|auth[_-]?token"
    rb"|client[_-]?secret|aws[_-]?secret[_-]?access[_-]?key|password)\b"
    rb"[\"']?\s*[:=]\s*([\"'])([^\s\"']{20,255})\1"
)
_ENV_ASSIGNMENT = re.compile(
    rb"(?m)^(?:export[ \t]+)?(?:API_KEY|API_TOKEN|ACCESS_TOKEN|AUTH_TOKEN"
    rb"|CLIENT_SECRET|AWS_SECRET_ACCESS_KEY|PASSWORD)[ \t]*=[ \t]*"
    rb"([A-Za-z0-9_+/=.-]{20,255})[ \t]*(?:#.*)?$"
)
_PRIVATE_KEY = re.compile(
    rb"-----BEGIN (?P<kind>(?:RSA |DSA |EC |OPENSSH |ENCRYPTED )?PRIVATE KEY)-----"
    rb"\s*(?P<body>[A-Za-z0-9+/=\r\n ]{64,})-----END (?P=kind)-----"
)


def _is_placeholder(value: bytes) -> bool:
    lowered = value.lower()
    markers = (b"example", b"placeholder", b"changeme", b"replace_me", b"replace-me",
               b"your_", b"your-", b"dummy", b"not_a_real", b"not-a-real", b"fake_",
               b"fake-", b"test_token", b"test-token", b"sample_token", b"sample-token")
    if any(marker in lowered for marker in markers):
        return True
    # Repeated filler is common in documentation and synthetic tests.
    return len(set(value.replace(b"_", b"").replace(b"-", b""))) < 8


def check_content(path: str, content: bytes) -> list[Finding]:
    """Find obvious secrets without including their values in any finding."""
    if b"\x00" in content:
        return []
    findings: list[Finding] = []
    for match in _PRIVATE_KEY.finditer(content):
        body = re.sub(rb"\s", b"", match.group("body"))
        if not _is_placeholder(body):
            findings.append(Finding(path, "private-key material detected; remove it and rotate if exposed",
                                    content.count(b"\n", 0, match.start()) + 1))
    for pattern, value_group, message in (
        (_TOKEN, 0, "recognisable credential detected; remove it and rotate if exposed"),
        (_ASSIGNMENT, 2, "possible embedded credential; use an environment variable or placeholder"),
        (_ENV_ASSIGNMENT, 1, "possible embedded credential; use an environment variable or placeholder"),
    ):
        for match in pattern.finditer(content):
            value = match.group(value_group)
            if not _is_placeholder(value):
                finding = Finding(path, message, content.count(b"\n", 0, match.start()) + 1)
                if finding not in findings:
                    findings.append(finding)
    return findings


def _without_code(text: str) -> str:
    """Mask common fenced/code-span examples while preserving line numbers."""
    result: list[str] = []
    fence_char = ""
    fence_length = 0
    for line in text.splitlines(keepends=True):
        fence = re.match(r"^\s{0,3}(`{3,}|~{3,})", line)
        if fence_char:
            if fence:
                marker = fence.group(1)
                if marker[0] == fence_char and len(marker) >= fence_length:
                    fence_char = ""
            result.append("\n" if line.endswith("\n") else "")
        elif fence:
            marker = fence.group(1)
            fence_char, fence_length = marker[0], len(marker)
            result.append("\n" if line.endswith("\n") else "")
        else:
            result.append(re.sub(r"(`+).*?\1", "", line))
    return "".join(result)


_INLINE_LINK = re.compile(
    r"!?\[[^\]\n]*\]\(\s*(?:<(?P<angle>[^>\n]+)>|"
    r"(?P<plain>(?:\\.|[^()\n]|\([^()\n]*\))*?))\s*\)"
)
_REFERENCE_LINK = re.compile(r"^\s{0,3}\[[^\]\n]+\]:\s*(.+)$", re.MULTILINE)


def _link_target(raw: str) -> str:
    raw = raw.strip()
    if raw.startswith("<") and ">" in raw:
        return raw[1:raw.index(">")]
    # A final quoted title is not part of the destination. Spaces otherwise
    # remain supported, including angle destinations and percent-encoded names.
    raw = re.sub(r'''\s+(?:"[^"]*"|'[^']*'|\([^)]*\))\s*$''', "", raw)
    return re.sub(r"\\([\\`*{}\[\]()#+\-.!_> ])", r"\1", raw)


def check_markdown_links(path: str, content: bytes, tracked_paths: set[str]) -> list[Finding]:
    """Validate local Markdown destinations against indexed files/directories."""
    if PurePosixPath(path).suffix.lower() not in {".md", ".markdown"}:
        return []
    text = _without_code(content.decode("utf-8", errors="replace"))
    links = [(match.start(), match.group("angle") or _link_target(match.group("plain")))
             for match in _INLINE_LINK.finditer(text)]
    links.extend((match.start(), _link_target(match.group(1)))
                 for match in _REFERENCE_LINK.finditer(text))
    findings: list[Finding] = []
    for offset, target in links:
        if not target or target.startswith(("#", "//")):
            continue
        try:
            parsed = urlsplit(target)
        except ValueError:
            findings.append(Finding(path, "invalid Markdown link destination", text.count("\n", 0, offset) + 1))
            continue
        if parsed.scheme or parsed.netloc:
            continue
        destination = unquote(parsed.path)
        if not destination:
            continue
        if destination.startswith("/"):
            resolved = posixpath.normpath(destination.lstrip("/"))
        else:
            resolved = posixpath.normpath(posixpath.join(posixpath.dirname(path), destination))
        exists = resolved in tracked_paths or (
            resolved == "." and bool(tracked_paths)
        ) or any(item.startswith(resolved.rstrip("/") + "/") for item in tracked_paths)
        if resolved == ".." or resolved.startswith("../") or not exists:
            findings.append(Finding(path, "relative Markdown link target is missing from the Git index",
                                    text.count("\n", 0, offset) + 1))
    return findings


def _git(root: Path, *arguments: str) -> bytes:
    try:
        result = subprocess.run(["git", "-C", str(root), *arguments], check=True,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except (OSError, subprocess.CalledProcessError) as error:
        raise RepositoryError("cannot read Git index; run inside a repository and resolve any unmerged entries") from error
    return result.stdout


def check_repository(root: Path) -> list[Finding]:
    paths = {item.decode("utf-8", errors="surrogateescape")
             for item in _git(root, "ls-files", "-z", "--cached").split(b"\x00") if item}
    findings: list[Finding] = []
    assets = {}
    if VOCABULARY_REGISTRY in paths:
        records = json.loads(_git(root, "cat-file", "blob", ":" + VOCABULARY_REGISTRY))
        if set(records) != {"wlasl_pose_only_islr.pth", "asl20-head.npz"}:
            raise RepositoryError("unexpected files in the team vocabulary registry")
        for name, item in records.items():
            path = "artifacts/vocabulary/" + name
            if path not in paths or not re.fullmatch("[0-9a-f]{64}", item["sha256"]) or not isinstance(item["size"], int) or item["size"] < 1:
                raise RepositoryError("missing or invalid registered team vocabulary asset")
            assets[path] = item
    for registry, bundle in PUBLIC_REGISTRIES.items():
        if registry in paths:
            assets.update(public_lfs_assets(_git(root, "cat-file", "blob", ":" + registry), bundle))
    for path in sorted(paths):
        size = int(_git(root, "cat-file", "-s", ":" + path).strip())
        findings.extend(check_path(path, size, set(assets)))
        if size > MAX_FILE_BYTES:
            continue
        content = _git(root, "cat-file", "blob", ":" + path)
        if path in assets:
            findings.extend(check_lfs_pointer(path, content, assets[path]))
        findings.extend(check_content(path, content))
        findings.extend(check_markdown_links(path, content, paths))
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    arguments = parser.parse_args(argv)
    try:
        findings = check_repository(arguments.root)
    except RepositoryError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    for finding in findings:
        location = finding.path + (f":{finding.line}" if finding.line else "")
        print(f"ERROR {location}: {finding.message}", file=sys.stderr)
    if findings:
        print("Check failed. This lightweight guard is not a complete security scan.", file=sys.stderr)
        return 1
    print("Repository checks passed. This lightweight guard is not a complete security scan.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
