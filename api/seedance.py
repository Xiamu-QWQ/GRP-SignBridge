"""Server-side text-to-video adapter for the two official Ark API hosts."""
import json
import os
import re
from typing import Annotated, Literal
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, StringConstraints

PROVIDERS = {
    "volcengine": "https://ark.cn-beijing.volces.com",
    "byteplus": "https://ark.ap-southeast.bytepluses.com",
}
TASK_PATH = "/api/v3/contents/generations/tasks"
TASK_ID = r"[A-Za-z0-9_-]{1,128}"
JobStatus = Literal["queued", "running", "succeeded", "failed", "cancelled", "expired"]


class VideoPrompt(BaseModel):
    model_config = ConfigDict(extra="forbid")
    prompt: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]


class VideoStatus(BaseModel):
    available: bool


class VideoSubmission(BaseModel):
    id: str


class VideoJob(BaseModel):
    id: str
    status: JobStatus
    video_url: str | None = None
    message: str | None = None


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class Seedance:
    def __init__(self):
        self.host = PROVIDERS.get(os.environ.get("SEEDANCE_PROVIDER", "volcengine").strip().lower())
        self.key = os.environ.get("ARK_API_KEY", "").strip()
        self.model = os.environ.get("SEEDANCE_MODEL", "").strip()
        self.opener = build_opener(NoRedirect())

    @property
    def available(self):
        return bool(self.host and self.key and self.model)

    def request(self, suffix="", payload=None):
        if not self.available:
            raise HTTPException(503, "Configure ARK_API_KEY, SEEDANCE_MODEL and a supported SEEDANCE_PROVIDER on the server.")
        request = Request(
            self.host + TASK_PATH + suffix,
            data=json.dumps(payload).encode("utf-8") if payload is not None else None,
            headers={"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"},
        )
        try:
            with self.opener.open(request, timeout=20) as response:
                reply = json.loads(response.read(65536))
        except HTTPError as error:
            error.close()
            status, message = {
                400: (422, "Seedance rejected the request. Check the prompt, server model ID and model settings."),
                401: (502, "Seedance rejected the server API key."),
                403: (502, "Check that the server API key can use the configured Seedance model."),
                404: (404, "This Seedance task is missing or expired.") if suffix else
                     (502, "Seedance did not find the configured model or endpoint."),
                429: (429, "Seedance is busy or the account has reached its limit. Try again shortly."),
            }.get(error.code, (502, "Seedance returned an error."))
            raise HTTPException(status, message) from error
        except (URLError, ValueError, OSError) as error:
            message = "Could not read the Seedance response."
            if payload is not None:
                message += " Check the provider console before submitting again."
            raise HTTPException(502, message) from error
        if not isinstance(reply, dict):
            raise HTTPException(502, "Seedance returned an invalid response.")
        return reply

    def submit(self, prompt):
        reply = self.request(payload={
            "model": self.model,
            "content": [{"type": "text", "text": prompt}],
            "duration": 5,
            "resolution": "720p",
            "ratio": "16:9",
            "generate_audio": False,
        })
        identifier = reply.get("id")
        if not isinstance(identifier, str) or not re.fullmatch(TASK_ID, identifier):
            raise HTTPException(502, "Seedance returned no usable task ID. Check the provider console before submitting again.")
        return VideoSubmission(id=identifier)

    def status(self, identifier):
        if not re.fullmatch(TASK_ID, identifier):
            raise HTTPException(404, "Invalid Seedance task ID.")
        reply = self.request(f"/{identifier}")
        status = reply.get("status")
        if status not in ("queued", "running", "succeeded", "failed", "cancelled", "expired"):
            raise HTTPException(502, "Seedance returned an unknown task status.")
        if status == "succeeded":
            content = reply.get("content")
            url = content.get("video_url") if isinstance(content, dict) else None
            try:
                parsed = urlsplit(url) if isinstance(url, str) else None
                if not parsed or parsed.scheme != "https" or not parsed.hostname or parsed.username is not None:
                    raise ValueError("Expected an HTTPS video URL.")
            except ValueError as error:
                raise HTTPException(502, "Seedance returned no usable video link.") from error
            return VideoJob(id=identifier, status=status, video_url=url)
        message = "Seedance could not generate this video. Check the provider console for details." if status == "failed" else None
        return VideoJob(id=identifier, status=status, message=message)


def router(provider):
    routes = APIRouter(prefix="/api/v2/video-generations")

    @routes.get("/status", response_model=VideoStatus)
    def availability():
        return VideoStatus(available=provider.available)

    @routes.post("", status_code=202, response_model=VideoSubmission)
    def submit(body: VideoPrompt):
        return provider.submit(body.prompt)

    @routes.get("/{identifier}", response_model=VideoJob)
    def status(identifier: str):
        return provider.status(identifier)

    return routes
