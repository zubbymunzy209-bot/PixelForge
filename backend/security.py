"""Request-level security helpers: origin checks and upload validation."""

import base64
import binascii
import re
from typing import Iterable, Sequence

ALLOWED_IMAGE_MIME = {
    "image/png",
    "image/jpeg",
    "image/webp",
    "image/gif",
    "image/heic",
    "image/heif",
}
ALLOWED_VIDEO_MIME = {"video/mp4", "video/quicktime", "video/webm"}


class UploadValidationError(ValueError):
    """Raised with a user-presentable message when an upload is rejected."""


def _pattern_to_regex(pattern: str) -> str:
    """Turn an origin pattern into a regex. "*" matches a host label sequence
    (letters, digits, "-" and "."), never "/" or ":", so
    "https://*.pages.dev" cannot match "https://evil.com/.pages.dev"."""
    return "^" + re.escape(pattern.rstrip("/")).replace(r"\*", r"[A-Za-z0-9.-]+") + "$"


def cors_origin_regex(allowed: Sequence[str]) -> str | None:
    """Combined regex for the wildcard patterns in ``allowed`` (for Starlette's
    allow_origin_regex), or None when there are none."""
    patterns = [p for p in allowed if "*" in p and p != "*"]
    if not patterns:
        return None
    return "|".join(f"(?:{_pattern_to_regex(p)})" for p in patterns)


def exact_origins(allowed: Sequence[str]) -> list[str]:
    return [p for p in allowed if "*" not in p]


def is_origin_allowed(origin: str | None, allowed: Sequence[str]) -> bool:
    """Browsers always send Origin on WebSocket handshakes. Non-browser clients
    (curl, scripts) send none; those are allowed since Origin is not an
    authentication mechanism, only a defence against cross-site browser abuse."""
    if "*" in allowed or origin is None:
        return True
    normalized = origin.rstrip("/")
    if normalized in allowed:
        return True
    return any(
        re.match(_pattern_to_regex(p), normalized)
        for p in allowed
        if "*" in p
    )


def _sniff_image(data: bytes) -> str | None:
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return "image/gif"
    if data[4:8] == b"ftyp" and data[8:12] in (
        b"heic", b"heix", b"mif1", b"msf1", b"heis", b"hevc",
    ):
        return "image/heic"
    return None


def validate_data_url(
    data_url: str, kind: str, max_bytes: int
) -> None:
    """Validate a base64 data URL. kind is "image" or "video".

    Remote http(s) URLs are allowed for images only when they appear in
    history (e.g. generated assets); they are not fetched here."""
    if not data_url.startswith("data:"):
        if kind == "image" and data_url.startswith(("http://", "https://")):
            return
        raise UploadValidationError(f"Unsupported {kind} input.")

    header, sep, payload = data_url.partition(",")
    if not sep or ";base64" not in header:
        raise UploadValidationError(f"Malformed {kind} data.")
    mime = header[5:].split(";", 1)[0].lower()
    allowed = ALLOWED_IMAGE_MIME if kind == "image" else ALLOWED_VIDEO_MIME
    if mime not in allowed:
        raise UploadValidationError(
            f"Unsupported {kind} type '{mime or 'unknown'}'. "
            f"Allowed: {', '.join(sorted(allowed))}."
        )

    # Cheap size check before decoding anything.
    approx = len(payload) * 3 // 4
    if approx > max_bytes:
        raise UploadValidationError(
            f"{kind.capitalize()} is too large "
            f"(limit {max_bytes // (1024 * 1024)} MB)."
        )

    if kind == "image":
        try:
            head = base64.b64decode(payload[:64] + "=" * (-len(payload[:64]) % 4))
        except (binascii.Error, ValueError):
            raise UploadValidationError("Malformed image data.")
        sniffed = _sniff_image(head)
        if sniffed is None:
            raise UploadValidationError(
                "File content is not a recognised image (PNG, JPEG, WebP, GIF, HEIC)."
            )


def validate_uploads(
    images: Iterable[str],
    videos: Iterable[str],
    max_image_bytes: int,
    max_video_bytes: int,
    max_files: int,
) -> None:
    image_list, video_list = list(images), list(videos)
    if len(image_list) + len(video_list) > max_files:
        raise UploadValidationError(f"Too many files (limit {max_files}).")
    for img in image_list:
        validate_data_url(img, "image", max_image_bytes)
    for vid in video_list:
        validate_data_url(vid, "video", max_video_bytes)
