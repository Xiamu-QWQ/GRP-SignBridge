"""Portable setup/doctor/smoke entry. Requires only Python's standard library to start."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import venv

ROOT = Path(__file__).resolve().parents[1]
CORE_LFS = "artifacts/stage-a/**,artifacts/vocabulary/**,test_videoSample/**"


def external_path(path: Path, repository: Path = ROOT) -> Path:
    path = path.expanduser().resolve()
    repository = repository.resolve()
    if path == repository or repository in path.parents:
        raise ValueError("SIGNBRIDGE_RUNTIME must be outside the code repository; private recordings, caches and the environment do not belong in Git.")
    return path


def configuration(environ=None, system=None):
    env = os.environ if environ is None else environ
    runtime = external_path(Path(env.get("SIGNBRIDGE_RUNTIME") or ROOT.parent / "runtime" / "unisign-stage-a"))
    virtual = runtime / ".venv"
    windows = (system or platform.system()) == "Windows"
    default_python = virtual / ("Scripts/python.exe" if windows else "bin/python")
    python = Path(env.get("SIGNBRIDGE_PYTHON") or default_python).expanduser().absolute()
    # Resolve the environment directory, not its Python symlink into the base installation.
    external_path(python.parent)
    assets = Path(env.get("SIGNBRIDGE_ASSETS") or ROOT / "artifacts" / "stage-a").expanduser().resolve()
    return runtime, virtual, python, assets, default_python


def run(arguments, **kwargs):
    print("+", " ".join(map(str, arguments)), flush=True)
    subprocess.run(list(map(str, arguments)), cwd=ROOT, check=True, **kwargs)


def python_details(python):
    import json
    result = subprocess.run([str(python), "-I", "-c",
        'import json,sys; print(json.dumps({"version":list(sys.version_info[:2]),"isolated":sys.prefix!=sys.base_prefix}))'],
        capture_output=True, text=True, check=True)
    return json.loads(result.stdout)


def check_environment_target(python):
    details = python_details(python)
    if details["version"] != [3, 12] or not details["isolated"]:
        raise ValueError("Use a dedicated Python 3.12 virtual environment. The selected environment was preserved without changes.")


def setup(runtime, virtual, python, assets, default_python):
    if sys.version_info[:2] != (3, 12):
        raise ValueError("Setup requires Python 3.12; use npm run setup to locate it.")
    for command in ("git", "node", "curl"):
        if not shutil.which(command):
            raise ValueError(f"Install {command} first, then rerun npm run setup.")
    has_checkout = (ROOT / ".git").exists()
    if has_checkout:
        run(["git", "lfs", "version"])
        run(["git", "lfs", "install", "--local"])
    if not python.exists():
        if python != default_python:
            raise ValueError("SIGNBRIDGE_PYTHON points to a missing executable; remove the override or supply an existing dedicated environment.")
        if virtual.exists() and any(virtual.iterdir()):
            raise ValueError("The existing .venv is incomplete. Choose a new external SIGNBRIDGE_RUNTIME or repair it; setup will not overwrite it.")
        runtime.mkdir(parents=True, exist_ok=True)
        print("Creating isolated Python 3.12 environment:", virtual, flush=True)
        venv.EnvBuilder(with_pip=True).create(virtual)
    check_environment_target(python)
    # Fetch only after confirming that an existing environment is safe to use.
    if has_checkout:
        run(["git", "lfs", "pull", "--include=" + CORE_LFS, "--exclude="])
    pip = [python, "-m", "pip", "--cache-dir", runtime / "cache" / "pip"]
    if platform.system() in {"Linux", "Windows"}:
        # Official CPU wheels avoid downloading NVIDIA dependencies on ordinary PCs.
        run(pip + ["install", "torch==2.6.0", "torchvision==0.21.0", "--index-url", "https://download.pytorch.org/whl/cpu"])
    run(pip + ["install", "-r", ROOT / "requirements-runtime.txt"])
    run([python, "-m", "pip", "check"])
    run([python, "-m", "recognition.stage_a", "prepare", "--runtime-root", runtime, "--asset-root", assets])
    run([python, "-m", "recognition.train_vocabulary", "install-release", "--runtime", runtime])
    run([python, "-m", "recognition.install_pose_library", "--runtime", runtime])
    run([python, "-m", "recognition.readiness", "--runtime-root", runtime, "--asset-root", assets])
    print("\nSetup complete. Run npm run studio to open http://127.0.0.1:4174/#/studio", flush=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["setup", "doctor", "smoke"])
    arguments, extra = parser.parse_known_args(argv)
    runtime, virtual, python, assets, default_python = configuration()
    if arguments.command == "setup":
        if extra:
            parser.error("setup has no additional flags; use the documented SIGNBRIDGE_* environment variables")
        setup(runtime, virtual, python, assets, default_python)
    else:
        if not python.is_file():
            raise ValueError("The model environment is missing. Run npm run setup first.")
        check_environment_target(python)
        module = "recognition.readiness" if arguments.command == "doctor" else "recognition.smoke"
        run([python, "-m", module, "--runtime-root", runtime, "--asset-root", assets, *extra])
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print(f"\nSignBridge setup/check failed: {error}\nSee docs/team-quickstart.md for recovery steps.", file=sys.stderr)
        raise SystemExit(1)
