"""Read-only checks of a fresh checkout's full local inference environment."""
from __future__ import annotations

import argparse
import importlib.metadata
import json
from pathlib import Path
import subprocess
import sys
from recognition.vocabulary_release import BUNDLE, inference_folder, verify_installed

from recognition.stage_a import DEFAULT_ASSETS, DEFAULT_RUNTIME, read_lock
from recognition.unisign_adapter import configure_local_cache, read_sample_manifest, require_external_runtime, verify_assets, verify_upstream

ROOT = Path(__file__).resolve().parents[1]


def pinned_requirements(path, visited=None):
    visited = set() if visited is None else visited
    path = Path(path).resolve()
    if path in visited:
        return {}
    visited.add(path)
    result = {}
    for original in path.read_text().splitlines():
        line = original.split("#", 1)[0].strip()
        if not line:
            continue
        if line.startswith("-r "):
            result.update(pinned_requirements(path.parent / line[3:].strip(), visited))
        elif "==" in line:
            package, version = line.split("==", 1)
            result[package.strip()] = version.strip()
        else:
            raise ValueError(f"Unsupported dependency entry in {path.name}: {line}")
    return result


def collect(runtime, assets):
    checks = []
    def check(name, action):
        try:
            detail = action()
            checks.append({"name": name, "ok": True, "detail": detail})
        except Exception as error:
            checks.append({"name": name, "ok": False, "detail": str(error)})

    check("Python 3.12 isolated environment", lambda: check_python())
    check("Pinned model and API packages", lambda: check_packages())
    check("Runtime outside repository", lambda: str(require_external_runtime(runtime)))
    lock = read_lock()
    check("Pinned Uni-Sign source", lambda: str(verify_upstream(runtime, lock)))
    check("Team vocabulary weights",
          lambda: "verified project bundle" if inference_folder(runtime) == BUNDLE else verify_installed(runtime))
    check("Model, tokenizer and Stage-A video hashes", lambda: {"verified_files": len(verify_assets(assets, lock))})
    check("14 labelled public ASL sample hashes", lambda: {"verified_samples": len(read_sample_manifest(ROOT / "test_videoSample" / "manifest.json")[1])})
    def libraries():
        # Importing libraries tests native wheel compatibility, not only package metadata.
        configure_local_cache(require_external_runtime(runtime))
        import torch
        import torchvision
        import transformers
        import onnxruntime
        import cv2
        import fastapi
        import multipart
        return {"torch": torch.__version__, "onnx_providers": onnxruntime.get_available_providers(), "opencv": cv2.__version__}
    check("Native model and web library imports", libraries)
    def ffmpeg():
        import imageio_ffmpeg
        binary = imageio_ffmpeg.get_ffmpeg_exe()
        result = subprocess.run([binary, "-version"], capture_output=True, text=True, check=True)
        return result.stdout.splitlines()[0]
    check("Bundled FFmpeg", ffmpeg)
    return {"ok": all(item["ok"] for item in checks), "checks": checks}


def check_python():
    if sys.version_info[:2] != (3, 12) or sys.prefix == sys.base_prefix:
        raise ValueError("Use the dedicated Python 3.12 model environment; run npm run setup.")
    return sys.version.split()[0]


def check_packages():
    installed, errors = {}, []
    for package, expected in pinned_requirements(ROOT / "requirements-runtime.txt").items():
        try:
            actual = importlib.metadata.version(package)
            installed[package] = actual
            if actual.split("+", 1)[0] != expected:
                errors.append(f"{package}: expected {expected}, got {actual}")
        except importlib.metadata.PackageNotFoundError:
            errors.append(f"Missing {package}=={expected}")
    if errors:
        raise ValueError("; ".join(errors) + ". Run npm run setup.")
    return installed


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime-root", type=Path, default=DEFAULT_RUNTIME)
    parser.add_argument("--asset-root", type=Path, default=DEFAULT_ASSETS)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    report = collect(args.runtime_root.expanduser().resolve(), args.asset_root.expanduser().resolve())
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for check in report["checks"]:
            print(f"[{'OK' if check['ok'] else 'FAIL'}] {check['name']}: {check['detail']}")
        print("\nReady: npm run studio" if report["ok"] else "\nNot ready. Follow docs/team-quickstart.md.")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
