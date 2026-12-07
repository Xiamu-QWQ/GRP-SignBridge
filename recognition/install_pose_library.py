"""Install the published avatar poses in the local runtime."""
import argparse
from hashlib import file_digest, sha256
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZipFile

from filelock import FileLock

from recognition.english_grammar import install_english_tagger
from recognition.sign_production import BUNDLED_POSE_DIRECTORY, POSE_NAME, pose_directory
from recognition.unisign_adapter import require_external_runtime

REVISION = "ea3dd5fd01af978622aad4a0747842a013b80c83"
ARCHIVE_URL = f"https://codeload.github.com/AndreaUnali/SignBridge/zip/{REVISION}"
POSE_PREFIX = f"SignBridge-{REVISION}/Pose/"
POSE_COUNT = 1917
POSE_SIZE = 687611767
POSE_DIGEST = "8378a8eb9b4d3a28f65f7088f9bfe13c9e69984efcd2b8bb3357f5fbcc95f293"


def verify(folder, bundled_names=()):
    files = sorted(path for path in folder.glob("*.json") if path.name not in bundled_names)
    if len(files) != POSE_COUNT or sum(path.stat().st_size for path in files) != POSE_SIZE:
        return False
    digest = sha256()
    for path in files:
        with path.open("rb") as stream:
            digest.update(path.name.encode("utf-8") + b"\0" + file_digest(stream, "sha256").digest())
    return digest.hexdigest() == POSE_DIGEST


def merge_bundled_poses(target, bundled):
    for source in bundled:
        destination = target / source.name
        content = source.read_bytes()
        if destination.is_file() and destination.read_bytes() == content:
            continue
        with TemporaryDirectory(dir=target) as staging:
            staged = Path(staging) / source.name
            staged.write_bytes(content)
            staged.replace(destination)


def extract_poses(archive, staging):
    with ZipFile(archive) as data:
        poses = [
            (entry, entry.filename.removeprefix(POSE_PREFIX))
            for entry in data.infolist()
            if entry.filename.startswith(POSE_PREFIX) and not entry.is_dir()
        ]
        if (len(poses) != POSE_COUNT or sum(entry.file_size for entry, _ in poses) != POSE_SIZE
                or len({name.lower() for _, name in poses}) != POSE_COUNT):
            raise ValueError("Unexpected contents in the pinned SignBridge archive.")
        for entry, name in poses:
            if not name.endswith(".json") or not POSE_NAME.fullmatch(name[:-5].lower()):
                raise ValueError("Unexpected filename in the pinned pose archive.")
            with data.open(entry) as source, (staging / name).open("xb") as destination:
                shutil.copyfileobj(source, destination)


def install(runtime):
    runtime = require_external_runtime(runtime)
    if os.environ.get("SIGNBRIDGE_POSES"):
        folder = pose_directory(runtime).resolve()
        if not any(folder.glob("*.json")):
            raise ValueError("SIGNBRIDGE_POSES must point to a pose directory containing JSON files.")
        return folder

    folder = runtime / "sign-production"
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / "Pose"
    bundled = sorted(BUNDLED_POSE_DIRECTORY.glob("*.json"))
    bundled_names = {path.name for path in bundled}
    with FileLock(folder / "install.lock"):
        if target.exists():
            if not verify(target, bundled_names):
                raise ValueError(f"The existing pose library at {target} differs from the pinned release. "
                                 "Move it aside and rerun npm run setup, or set SIGNBRIDGE_POSES to use it explicitly.")
            merge_bundled_poses(target, bundled)
            return target

        # Reuse the same upstream data if it has already been downloaded manually.
        local = pose_directory(runtime)
        with TemporaryDirectory(dir=folder) as temp:
            staging = Path(temp) / "Pose"
            staging.mkdir()
            if verify(local):
                for path in local.glob("*.json"):
                    shutil.copyfile(path, staging / path.name)
            else:
                archive = Path(temp) / "SignBridge.zip"
                print("Downloading the pinned 2D ASL pose library from AndreaUnali/SignBridge.", flush=True)
                subprocess.run([
                    "curl", "--fail", "--location", "--retry", "2", "--connect-timeout", "15",
                    "--proto", "=https", "--max-filesize", str(POSE_SIZE),
                    "--output", str(archive), ARCHIVE_URL,
                ], check=True)
                extract_poses(archive, staging)
            if not verify(staging):
                raise ValueError("ASL pose library checksum mismatch.")
            if bundled_names.intersection(path.name for path in staging.glob("*.json")):
                raise ValueError("A bundled pose conflicts with the pinned upstream library.")
            merge_bundled_poses(staging, bundled)
            staging.rename(target)
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", type=Path, required=True)
    args = parser.parse_args()
    try:
        runtime = require_external_runtime(args.runtime)
        print(f"ASL avatar pose library: {install(runtime)}")
        print(f"English grammar model: {install_english_tagger(runtime)}")
    except (BadZipFile, OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"ASL generation setup failed: {error}\n")


if __name__ == "__main__":
    main()
