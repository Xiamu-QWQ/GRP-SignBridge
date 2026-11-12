"""One model worker and bounded, ephemeral jobs. Uploaded media never enters Git."""
import logging
from pathlib import Path
import queue
import re
import shutil
import threading
import time
import uuid
from filelock import FileLock, Timeout

from api.video import prepare_clip
from recognition.unisign_adapter import InferenceCancelled, require_external_runtime

LOG = logging.getLogger(__name__)
TERMINAL = {"completed", "failed", "cancelled"}


class JobManager:
    def __init__(self, engine, runtime, prepare=prepare_clip, ttl=900):
        self.engine, self.prepare, self.ttl = engine, prepare, ttl
        self.root = require_external_runtime(Path(runtime)) / "web-jobs"
        self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.runtime_lock = FileLock(self.root / "worker.lock")
        try:
            self.runtime_lock.acquire(timeout=0)
        except Timeout as error:
            raise RuntimeError("This runtime already has a translation server. Reuse it or select a separate runtime.") from error
        self.jobs = {}
        self.lock = threading.RLock()
        self.queue = queue.Queue()
        self.stop = threading.Event()
        self.state, self.error = "loading", None
        # UUID directories are owned by this service; clean up leftovers from a crash.
        for path in self.root.iterdir():
            if re.fullmatch(r"[0-9a-f]{32}", path.name) and path.is_dir() and not path.is_symlink():
                shutil.rmtree(path)

    def start(self):
        self.worker = threading.Thread(target=self._work, daemon=True, name="asl-model")
        self.worker.start()

    def close(self):
        self.stop.set()
        with self.lock:
            for identifier in list(self.jobs):
                self.cancel(identifier)
        self.queue.put(None)
        self.worker.join(timeout=10)
        if not self.worker.is_alive():
            self.runtime_lock.release()

    def _clean_expired(self):
        now = time.time()
        for identifier, job in list(self.jobs.items()):
            if job["status"] in TERMINAL and now - job["updated_at"] > self.ttl:
                self.jobs.pop(identifier)

    def status(self):
        with self.lock:
            self._clean_expired()
            return {"api_version": "2.2.0", "default_mode": "auto", "state": self.state, "error": self.error,
                    "vocabulary": self.engine.vocabulary_status,
                    "model": "Uni-Sign How2Sign pose-only", "sign_language": "ASL",
                    "example_only": self.engine.example_only,
                    "active_jobs": sum(job["status"] not in TERMINAL for job in self.jobs.values()),
                    "limits": {"upload_bytes": 128 * 1024 * 1024, "clip_seconds": 30,
                               "frames": 1024, "jobs": 3, "result_ttl_seconds": self.ttl}}

    def reserve(self, start_ms, end_ms, source_type, mode="auto"):
        with self.lock:
            self._clean_expired()
            if self.state != "ready":
                raise RuntimeError("The model is still loading or unavailable.")
            if mode == "vocabulary" and not self.engine.vocabulary_status["available"]:
                raise RuntimeError("The project vocabulary model is unavailable on this computer.")
            if sum(job["status"] not in TERMINAL for job in self.jobs.values()) >= 3:
                raise queue.Full()
            identifier = uuid.uuid4().hex
            directory = self.root / identifier
            directory.mkdir(mode=0o700)
            self.jobs[identifier] = {"id": identifier, "status": "uploading", "source_type": source_type, "mode": mode,
                "selection": {"start_ms": start_ms, "end_ms": end_ms}, "created_at": time.time(),
                "updated_at": time.time(), "progress": None, "result": None, "error": None,
                "cancel": threading.Event(), "directory": directory}
            return identifier, directory

    def update(self, identifier, **values):
        with self.lock:
            job = self.jobs[identifier]
            job.update(values, updated_at=time.time())

    def submit(self, identifier):
        self.update(identifier, status="queued")
        self.queue.put(identifier)

    def snapshot(self, identifier):
        with self.lock:
            self._clean_expired()
            job = self.jobs.get(identifier)
            if job is None:
                return None
            return {key: value for key, value in job.items() if key not in {"cancel", "directory", "enqueued_perf"}} | {
                "api_version": "2.2.0", "example_only": self.engine.example_only}

    def cancel(self, identifier):
        with self.lock:
            job = self.jobs.get(identifier)
            if job is None:
                return False
            job["cancel"].set()
            if job["status"] in TERMINAL or job["status"] in {"uploading", "queued"}:
                self.update(identifier, status="cancelled", result=None)
                shutil.rmtree(job["directory"], ignore_errors=True)
            # The worker removes files once its open handles/subprocess are closed.
            return True

    def discard(self, identifier):
        with self.lock:
            job = self.jobs.pop(identifier, None)
        if job:
            shutil.rmtree(job["directory"], ignore_errors=True)

    def _work(self):
        try:
            self.engine.warmup()
            self.state = "ready"
        except Exception:
            LOG.exception("ASL model startup failed")
            self.state, self.error = "failed", "Model unavailable. Check local assets, environment and server logs."
            return
        while not self.stop.is_set():
            try:
                identifier = self.queue.get(timeout=30)
            except queue.Empty:
                with self.lock:
                    self._clean_expired()
                continue
            if identifier is None:
                return
            with self.lock:
                job = self.jobs.get(identifier)
                if job is not None and not job["cancel"].is_set():
                    self.update(identifier, status="preparing")
            if job is None:
                continue
            started = time.perf_counter()
            cancelled = lambda: job["cancel"].is_set() or self.stop.is_set()
            try:
                if cancelled():
                    raise InferenceCancelled()
                clip = job["directory"] / "selected.mp4"
                selection = self.prepare(job["directory"] / "input.video", clip,
                                         **job["selection"], cancelled=cancelled)
                preparation_seconds = time.perf_counter() - started
                def progress(stage, done, total):
                    self.update(identifier, status=stage, progress={"frames_done": done, "frames_total": total})
                result = self.engine.infer(clip, progress, cancelled, mode=job["mode"])
                if cancelled():
                    raise InferenceCancelled()
                result["selection"] = selection
                result["timings"].update(preparation_seconds=round(preparation_seconds, 3),
                    processing_seconds=round(time.perf_counter() - started, 3),
                    queue_seconds=round(started - job.get("enqueued_perf", started), 3))
                self.update(identifier, status="completed", result=result)
            except InferenceCancelled:
                self.update(identifier, status="cancelled", result=None)
            except ValueError as error:
                self.update(identifier, status="failed", error={"code": "invalid_video", "message": str(error)})
            except Exception:
                LOG.exception("ASL job %s failed", identifier)
                self.update(identifier, status="failed", error={"code": "inference_failed",
                    "message": "Translation failed. Retry with a clear, complete ASL sentence; check server logs if it repeats."})
            finally:
                shutil.rmtree(job["directory"], ignore_errors=True)
