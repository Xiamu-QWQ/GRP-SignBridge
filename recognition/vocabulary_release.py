"""Install the two published team weights into the runtime used by the web worker."""
import json
import os
from pathlib import Path
import shutil
from tempfile import NamedTemporaryFile

from recognition.unisign_adapter import require_external_runtime, sha256_file

BUNDLE = Path(__file__).resolve().parents[1] / "artifacts/vocabulary"
BASE = "wlasl_pose_only_islr.pth"
HEAD = "asl20-head.npz"


def release():
    files = json.loads((BUNDLE / "manifest.json").read_text(encoding="utf-8"))
    if set(files) != {BASE, HEAD}:
        raise ValueError("Expected exactly the two ASL-20 inference weights.")
    return files


def matches(path, spec):
    return path.is_file() and path.stat().st_size == spec["size"] and sha256_file(path) == spec["sha256"]


def verify_bundle(folder):
    files = release()
    for name, spec in files.items():
        if not matches(folder / name, spec):
            raise ValueError(f"{name} is missing or differs from the team release. Install the published ASL-20 weights.")
    return files[HEAD]["sha256"]


def verify_installed(runtime):
    return verify_bundle(runtime / "vocabulary")


def inference_folder(runtime):
    installed = runtime / "vocabulary"
    if (installed / HEAD).is_file():
        return installed
    if (BUNDLE / HEAD).is_file() and (BUNDLE / HEAD).stat().st_size == release()[HEAD]["size"]:
        verify_bundle(BUNDLE)
        return BUNDLE
    return installed


def install(runtime):
    target = require_external_runtime(runtime) / "vocabulary"
    target.mkdir(parents=True, exist_ok=True)
    files = release()
    for name, spec in files.items():
        if not matches(BUNDLE / name, spec):
            raise ValueError(f"Invalid Git LFS asset: {name}. Pull the vocabulary bundle and retry setup.")
    for name in (BASE, HEAD):
        dest = target / name
        if matches(dest, files[name]):
            continue
        with NamedTemporaryFile(dir=target, delete=False) as stream:
            temp = Path(stream.name)
        try:
            shutil.copyfile(BUNDLE / name, temp)
            if not matches(temp, files[name]):
                raise ValueError(f"Copied {name} failed verification.")
            if name == HEAD and dest.is_file():
                # Retain any locally trained head before activating the shared one.
                backup = dest.with_name("previous-" + sha256_file(dest) + ".npz")
                if not backup.exists():
                    shutil.copyfile(dest, backup)
            os.replace(temp, dest)
        finally:
            temp.unlink(missing_ok=True)
    return files[HEAD]["sha256"]
