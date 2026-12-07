"""Decode and accurately trim a user-selected interval; never infer a sentence boundary."""
import math
from pathlib import Path
import subprocess
import time

from recognition.unisign_adapter import InferenceCancelled

MAX_UPLOAD = 128 * 1024 * 1024
MAX_SECONDS = 30
MAX_FRAMES = 1024


def validate_range(start_ms, end_ms):
    if not all(math.isfinite(value) for value in (start_ms, end_ms)):
        raise ValueError("Start and end must be finite times.")
    if start_ms < 0 or end_ms <= start_ms:
        raise ValueError("Choose an end time after the start time.")
    if end_ms - start_ms > MAX_SECONDS * 1000:
        raise ValueError("Select a complete sentence of at most 30 seconds.")


def validate_container(header):
    if not (header.startswith(b"\x1aE\xdf\xa3") or (len(header) >= 12 and header[4:8] == b"ftyp")):
        raise ValueError("Choose a real MP4, MOV or WebM video.")


def prepare_clip(source: Path, target: Path, start_ms, end_ms, cancelled=lambda: False):
    import cv2
    import imageio_ffmpeg

    validate_range(start_ms, end_ms)
    # Seeking after -i decodes to the selected instant instead of copying at a keyframe.
    command = [imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-nostdin",
               "-protocol_whitelist", "file,pipe", "-i", str(source), "-ss", f"{start_ms / 1000:.6f}",
               "-t", f"{(end_ms-start_ms) / 1000:.6f}", "-map", "0:v:0", "-an", "-sn", "-dn",
               "-vf", "scale=w='min(1280,iw)':h='min(1280,ih)':force_original_aspect_ratio=decrease:force_divisible_by=2",
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
               "-fps_mode", "vfr", "-movflags", "+faststart", "-y", str(target)]
    with subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as process:
        deadline = time.monotonic() + 120
        while process.poll() is None:
            if cancelled() or time.monotonic() > deadline:
                process.kill()
                process.wait()
                if cancelled():
                    raise InferenceCancelled()
                raise ValueError("Video preparation timed out. Try a shorter source file.")
            time.sleep(0.05)
        if process.returncode:
            raise ValueError("This video cannot be decoded. Try a different MP4 or WebM file.")
    capture = cv2.VideoCapture(str(target))
    try:
        frames = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = float(capture.get(cv2.CAP_PROP_FPS))
        if not capture.isOpened() or not math.isfinite(fps) or fps <= 0 or frames < 1:
            raise ValueError("The selected range contains no decodable video frames.")
        duration = frames / fps
        requested = (end_ms - start_ms) / 1000
        # A rounded browser duration can differ by one frame; a cut beyond EOF cannot.
        if duration < requested - max(0.15, 2 / fps):
            raise ValueError("The selected end is beyond the video. Adjust the trim and retry.")
        if frames > MAX_FRAMES or duration > MAX_SECONDS + 1 / fps + 0.01:
            raise ValueError("Select a shorter range (maximum 30 seconds / 1,024 full frames).")
        return {"start_ms": start_ms, "end_ms": end_ms, "duration_seconds": round(duration, 3),
                "frames": frames, "fps": round(fps, 3)}
    finally:
        capture.release()
