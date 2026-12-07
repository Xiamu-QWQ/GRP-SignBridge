"""Same-origin English-to-ASL avatar production API."""
from subprocess import TimeoutExpired
from threading import Lock
from typing import Annotated

from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, ConfigDict, StringConstraints

PATH = "/api/v2/asl-videos"


class AvatarText(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]


class AvatarStatus(BaseModel):
    available: bool
    renderer: str
    message: str | None = None


def router(production):
    routes = APIRouter(prefix=PATH)
    render_lock = Lock()

    @routes.get("/status", response_model=AvatarStatus)
    def avatar_status():
        available = production.available
        return AvatarStatus(
            available=available,
            renderer="local-asl-avatar",
            message=None if available else "Run npm run setup to install the pose library and English grammar model, then restart SignBridge.",
        )

    @routes.post("", response_class=Response, responses={
        200: {"description": "Silent H.264 MP4", "content": {"video/mp4": {"schema": {"type": "string", "format": "binary"}}}},
        429: {"description": "Another video is rendering"},
        500: {"description": "Rendering failed"},
        503: {"description": "Local renderer unavailable"},
    })
    def generate_avatar(body: AvatarText):
        if not production.available:
            raise HTTPException(503, "The local ASL avatar renderer is unavailable.")
        if not render_lock.acquire(blocking=False):
            raise HTTPException(429, "An ASL video is already rendering. Try again shortly.")
        try:
            return Response(production.render(body.text), media_type="video/mp4")
        except ValueError as error:
            raise HTTPException(422, str(error)) from error
        except (OSError, RuntimeError, TimeoutExpired) as error:
            raise HTTPException(500, "The local ASL video could not be rendered.") from error
        finally:
            render_lock.release()

    return routes
