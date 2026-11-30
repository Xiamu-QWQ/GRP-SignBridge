"""Exercise the real local web/API/model with a locked public ASL sentence."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import http.client
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import uuid

from recognition.stage_a import DEFAULT_ASSETS, DEFAULT_RUNTIME
from recognition.vocabulary_release import HEAD, release
from recognition.unisign_adapter import read_sample_manifest, require_external_runtime

ROOT = Path(__file__).resolve().parents[1]


def request(port, method, path, body=None, headers=None, *, decode_json=True):
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=15)
    try:
        connection.request(method, path, body=body, headers=headers or {})
        response = connection.getresponse()
        payload = response.read()
        if not 200 <= response.status < 300:
            raise RuntimeError(f"Local API returned HTTP {response.status}: {payload[:300].decode(errors='replace')}")
        return json.loads(payload) if decode_json else payload
    finally:
        connection.close()


def require_real_service(status):
    if status.get("api_version") != "2.2.0" or status.get("sign_language") != "ASL" or status.get("example_only") is not False:
        raise ValueError("This port is not the real SignBridge ASL API. Select a free PORT.")


def multipart(sample, *, mode=None):
    boundary = "signbridge-" + uuid.uuid4().hex
    pieces = []
    fields = {"start_ms": "0", "end_ms": str(sample["duration_seconds"] * 1000), "source_type": "upload"}
    if mode is not None:
        fields["mode"] = mode
    for key, value in fields.items():
        pieces.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{key}"\r\n\r\n{value}\r\n'.encode())
    pieces.append(f'--{boundary}\r\nContent-Disposition: form-data; name="video"; filename="camera.mp4"\r\nContent-Type: video/mp4\r\n\r\n'.encode())
    pieces.extend([Path(sample["path"]).read_bytes(), f'\r\n--{boundary}--\r\n'.encode()])
    # The English reference is deliberately absent from the request.
    return b"".join(pieces), {"Content-Type": f"multipart/form-data; boundary={boundary}"}


def check_result(job, sample):
    result = job.get("result") or {}
    if job.get("status") != "completed":
        raise ValueError(f"The real model did not complete: {job.get('error') or job.get('status')}")
    if job.get("example_only") is not False or result.get("example_only") is not False:
        raise ValueError("Fixture output cannot pass the real-model check.")
    if job.get("mode") != "auto":
        raise ValueError("The studio did not use automatic recognition.")
    if not isinstance(result.get("text"), str) or not result["text"].strip():
        raise ValueError("The model returned no text.")
    if result.get("frames") != sample["frames"] or result.get("selected_frames") != sample["frames"]:
        raise ValueError("The selected sentence was not processed with all its frames.")
    if result["text"].strip().casefold().rstrip(".!?") != sample["reference"].strip().casefold().rstrip(".!?"):
        raise ValueError("Automatic recognition did not preserve the words of the locked smoke sentence.")
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime-root", type=Path, default=DEFAULT_RUNTIME)
    parser.add_argument("--asset-root", type=Path, default=DEFAULT_ASSETS)
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", "4174")))
    parser.add_argument("--timeout", type=float, default=180)
    args = parser.parse_args(argv)
    if not 1 <= args.port <= 65535 or args.timeout <= 0:
        parser.error("Use a valid PORT and positive timeout.")
    runtime = require_external_runtime(args.runtime_root)
    _, samples = read_sample_manifest(ROOT / "test_videoSample" / "manifest.json")
    sample = next(item for item in samples if item["source_clip_id"] == "-98tdkCF-sY_9-5-rgb_front.mp4")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:8]
    evidence = runtime / "smoke-tests" / stamp
    evidence.mkdir(parents=True)
    commit = None
    if (ROOT / ".git").exists():
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    report = {"purpose": "public_train_sample_functional_check_not_accuracy", "ok": False,
              "repository_commit": commit,
              "sample": {key: sample[key] for key in ("source_clip_id", "sha256", "reference", "frames", "duration_seconds")},
              "url": f"http://127.0.0.1:{args.port}", "reference_sent_to_model": False}
    server = None
    identifier = None
    log = None
    try:
        try:
            status = request(args.port, "GET", "/api/v2/status")
            require_real_service(status)
        except ConnectionRefusedError:
            env = dict(os.environ, PORT=str(args.port), SIGNBRIDGE_RUNTIME=str(runtime),
                       SIGNBRIDGE_ASSETS=str(args.asset_root.resolve()), SIGNBRIDGE_UI_TESTS="0")
            log = (evidence / "server.log").open("w")
            server = subprocess.Popen([sys.executable, "-m", "api.server"], cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
        report["started_own_server"] = server is not None
        deadline = time.monotonic() + args.timeout
        while True:
            if server is not None and server.poll() is not None:
                raise RuntimeError("The test server exited. Check the saved server.log.")
            try:
                status = request(args.port, "GET", "/api/v2/status")
                require_real_service(status)
                if status["state"] == "failed":
                    raise RuntimeError(status.get("error") or "Model startup failed.")
                if status["state"] == "ready":
                    vocabulary = status.get("vocabulary") or {}
                    if (not vocabulary.get("available") or len(vocabulary.get("labels", [])) != 20
                            or vocabulary.get("revision") != release()[HEAD]["sha256"]):
                        raise ValueError("The service has not loaded the shared ASL-20 model. Run setup and restart the server.")
                    report["vocabulary_revision"] = vocabulary["revision"]
                    break
            except ConnectionRefusedError:
                pass
            if time.monotonic() > deadline:
                raise TimeoutError("Model startup timed out. See the server log and npm run doctor.")
            time.sleep(.5)
        web_files = ["index.html", "js/app.js", "js/studio.js", "js/video-flow.js", "js/capture.js", "video-flow.css"]
        for relative in web_files:
            served = request(args.port, "GET", "/" if relative == "index.html" else "/" + relative, decode_json=False)
            if served != (ROOT / "dist" / relative).read_bytes():
                raise ValueError(f"The server is serving another web version: {relative}. Use a free PORT for this checkout.")
        report["web_files_verified"] = web_files
        print("Model and current web assets ready. Submitting the complete public ASL sample…", flush=True)
        body, headers = multipart(sample)
        started = time.perf_counter()
        job = request(args.port, "POST", "/api/v2/translations", body, headers)
        identifier = job["id"]
        while job["status"] not in {"completed", "failed", "cancelled"}:
            if time.perf_counter() - started > args.timeout:
                raise TimeoutError("Translation timed out; cancellation was requested.")
            time.sleep(.5)
            job = request(args.port, "GET", "/api/v2/translations/" + identifier)
        report["job"] = job
        result = check_result(job, sample)
        report.update(ok=True, request_to_result_seconds=round(time.perf_counter() - started, 3))
        print("Model output:", result["text"], flush=True)
        print("Original reference (not model input):", sample["reference"], flush=True)
        print(f"Full frames: {result['selected_frames']}/{sample['frames']}", flush=True)
    except Exception as error:
        report["error"] = str(error)
        print("Smoke check failed:", error, file=sys.stderr)
    finally:
        if identifier:
            try:
                request(args.port, "DELETE", "/api/v2/translations/" + identifier)
            except Exception:
                pass
        if server is not None:
            server.terminate()
            try:
                server.wait(timeout=15)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait()
        if log:
            log.close()
        (evidence / "result.json").write_text(json.dumps(report, indent=2) + "\n")
        print("Evidence:", evidence / "result.json", flush=True)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
