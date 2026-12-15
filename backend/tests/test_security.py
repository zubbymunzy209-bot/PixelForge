import base64

import pytest

from security import (
    UploadValidationError,
    is_origin_allowed,
    validate_data_url,
    validate_uploads,
)

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32


def png_url(extra: int = 0) -> str:
    return "data:image/png;base64," + base64.b64encode(PNG + b"\x00" * extra).decode()


def test_origin_allowed_and_rejected():
    allowed = ["https://app.example.com"]
    assert is_origin_allowed("https://app.example.com", allowed)
    assert is_origin_allowed("https://app.example.com/", allowed)
    assert not is_origin_allowed("https://evil.example", allowed)
    assert is_origin_allowed(None, allowed)
    assert is_origin_allowed("https://anything", ["*"])


def test_valid_png_passes():
    validate_data_url(png_url(), "image", 1024)


def test_rejects_wrong_mime():
    with pytest.raises(UploadValidationError):
        validate_data_url("data:text/html;base64,PGh0bWw+", "image", 1024)


def test_rejects_spoofed_image_content():
    spoof = "data:image/png;base64," + base64.b64encode(b"<script>alert(1)</script>").decode()
    with pytest.raises(UploadValidationError):
        validate_data_url(spoof, "image", 1024)


def test_rejects_oversized():
    with pytest.raises(UploadValidationError):
        validate_data_url(png_url(5000), "image", 1024)


def test_rejects_too_many_files():
    with pytest.raises(UploadValidationError):
        validate_uploads([png_url()] * 3, [], 1024, 1024, 2)


def test_rejects_non_data_url_for_video():
    with pytest.raises(UploadValidationError):
        validate_data_url("http://x/y.mp4", "video", 1024)


def test_wildcard_origin_patterns():
    allowed = ["https://pixelforge.pages.dev", "https://*.pixelforge.pages.dev"]
    assert is_origin_allowed("https://pixelforge.pages.dev", allowed)
    assert is_origin_allowed("https://abc123.pixelforge.pages.dev", allowed)
    assert is_origin_allowed("https://feature-x.pixelforge.pages.dev/", allowed)
    # Must not be fooled by lookalikes or other schemes/paths
    assert not is_origin_allowed("https://pixelforge.pages.dev.evil.com", allowed)
    assert not is_origin_allowed("https://evil.com/.pixelforge.pages.dev", allowed)
    assert not is_origin_allowed("http://abc.pixelforge.pages.dev", allowed)
    assert not is_origin_allowed("https://xpixelforge.pages.dev", allowed)


def test_cors_regex_helpers():
    from security import cors_origin_regex, exact_origins
    import re

    allowed = ["https://app.example.com", "https://*.example.pages.dev"]
    assert exact_origins(allowed) == ["https://app.example.com"]
    rx = cors_origin_regex(allowed)
    assert rx is not None
    assert re.match(rx, "https://pr-1.example.pages.dev")
    assert not re.match(rx, "https://example.pages.dev.attacker.io")
    assert cors_origin_regex(["https://app.example.com"]) is None
