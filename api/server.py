"""Local, same-origin ASL web app. Run: python -m api.server (one process/worker)."""
from contextlib import asynccontextmanager
import os
from pathlib import Path
import queue
import time

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool

from api.jobs import JobManager
from api.schemas import Mode, ServiceStatus, TranslationJob
from api.video import MAX_UPLOAD, validate_container, validate_range
from recognition.stage_a import DEFAULT_ASSETS, DEFAULT_RUNTIME
from recognition.service import ASLEngine

REPOSITORY = Path(__file__).resolve().parents[1]


class UploadLimit:
    """Bound request bytes before multipart parsing, including chunked bodies."""
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] != "POST":
            return await self.app(scope, receive, send)
        maximum = MAX_UPLOAD + 1024 * 1024  # multipart envelope
        headers = dict(scope["headers"])
        try:
            length = int(headers.get(b"content-length", b"0"))
        except ValueError:
            length = maximum + 1
        if length > maximum:
            return await JSONResponse({"detail": "Video exceeds the 128 MiB upload limit."}, 413)(scope, receive, send)
        total = 0
        async def bounded_receive():
            nonlocal total
            message = await receive()
            total += len(message.get("body", b""))
            if total > maximum:
                raise HTTPException(413, "Video exceeds the 128 MiB upload limit.")
            return message
        await self.app(scope, bounded_receive, send)


def create_app(engine=None, runtime=None, prepare=None):
    runtime = Path(runtime or os.environ.get("SIGNBRIDGE_RUNTIME") or DEFAULT_RUNTIME)
    engine = engine or ASLEngine(runtime, os.environ.get("SIGNBRIDGE_ASSETS") or DEFAULT_ASSETS,
                                 os.environ.get("SIGNBRIDGE_DEVICE") or "cpu")
    manager = None

    @asynccontextmanager
    async def lifespan(_app):
        nonlocal manager
        manager = JobManager(engine, runtime, **({"prepare": prepare} if prepare else {}))
        app.state.manager = manager
        manager.start()
        try:
            yield
        finally:
            await run_in_threadpool(manager.close)

    app = FastAPI(title="SignBridge ASL Video Translation", version="2.1.0", lifespan=lifespan)
    app.add_middleware(UploadLimit)

    @app.middleware("http")
    async def local_request(request: Request, call_next):
        # Same-origin API: do not let an unrelated site post local camera footage.
        origin = request.headers.get("origin")
        if request.url.path.startswith("/api/") and origin and origin != str(request.base_url).rstrip("/"):
            return JSONResponse({"detail": "Use the same-origin SignBridge application."}, 403)
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "same-origin"
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.get("/api/v2/status", response_model=ServiceStatus)
    def status():
        return manager.status()

    @app.post("/api/v2/translations", status_code=202, response_model=TranslationJob)
    async def submit(video: UploadFile = File(...), start_ms: float = Form(...),
                     end_ms: float = Form(...), source_type: str = Form("upload"), mode: Mode = Form("sentence")):
        try:
            validate_range(start_ms, end_ms)
        except ValueError as error:
            raise HTTPException(422, str(error)) from error
        if source_type not in {"upload", "recording"}:
            raise HTTPException(422, "source_type must be upload or recording.")
        try:
            identifier, directory = manager.reserve(start_ms, end_ms, source_type, mode)
        except queue.Full as error:
            raise HTTPException(429, "Translation queue is full. Please try again shortly.") from error
        except RuntimeError as error:
            raise HTTPException(503, str(error)) from error
        try:
            size = 0
            with (directory / "input.video").open("wb") as destination:
                while block := await video.read(1024 * 1024):
                    if size == 0:
                        validate_container(block[:16])
                    size += len(block)
                    if size > MAX_UPLOAD:
                        raise HTTPException(413, "Video exceeds the 128 MiB upload limit.")
                    destination.write(block)
            if size == 0:
                raise ValueError("Choose a video with recorded frames.")
            manager.update(identifier, enqueued_perf=time.perf_counter())
            manager.submit(identifier)
            return manager.snapshot(identifier)
        except BaseException as error:
            manager.discard(identifier)
            if isinstance(error, ValueError):
                raise HTTPException(415, str(error)) from error
            raise
        finally:
            await video.close()

    @app.get("/api/v2/translations/{identifier}", response_model=TranslationJob)
    def translation(identifier: str):
        job = manager.snapshot(identifier)
        if job is None:
            raise HTTPException(404, "Translation expired or does not exist.")
        return job

    @app.delete("/api/v2/translations/{identifier}", status_code=202)
    def cancel(identifier: str):
        if not manager.cancel(identifier):
            raise HTTPException(404, "Translation expired or does not exist.")
        return {"id": identifier, "cancellation_requested": True}

    if os.environ.get("SIGNBRIDGE_UI_TESTS") == "1":
        app.mount("/__test__", StaticFiles(directory=REPOSITORY / "tests" / "browser", html=True))
    app.mount("/", StaticFiles(directory=REPOSITORY / "dist", html=True), name="web")
    return app


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(create_app(), host="127.0.0.1", port=int(os.environ.get("PORT", "4173")), workers=1)
