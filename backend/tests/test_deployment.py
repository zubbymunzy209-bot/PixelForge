import importlib

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(autouse=True)
def _restore_modules(monkeypatch):
    """These tests reload config-derived modules with patched env vars; undo the
    env first, then reload again so later tests see pristine module state."""
    yield
    monkeypatch.undo()
    import config, main
    from agent.tools import local_assets

    for mod in (config, local_assets, main):
        importlib.reload(mod)


def test_health_endpoint_reveals_nothing():
    from main import app

    r = TestClient(app).get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_cors_preflight_allows_configured_origin_only(monkeypatch):
    monkeypatch.setenv("CORS_ORIGINS", "https://app.example.pages.dev,https://*.example.pages.dev")
    import config, main

    importlib.reload(config)
    importlib.reload(main)
    client = TestClient(main.app)
    ok = client.options(
        "/api/providers",
        headers={"Origin": "https://pr-7.example.pages.dev", "Access-Control-Request-Method": "GET"},
    )
    assert ok.headers.get("access-control-allow-origin") == "https://pr-7.example.pages.dev"
    bad = client.options(
        "/api/providers",
        headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "GET"},
    )
    assert "access-control-allow-origin" not in bad.headers


def test_railway_domain_sets_asset_base_url(monkeypatch):
    monkeypatch.delenv("LOCAL_ASSET_BASE_URL", raising=False)
    monkeypatch.setenv("RAILWAY_PUBLIC_DOMAIN", "pixelforge-prod.up.railway.app")
    import config

    importlib.reload(config)
    assert config.LOCAL_ASSET_BASE_URL == "https://pixelforge-prod.up.railway.app"


def test_own_public_host_assets_are_read_from_disk(monkeypatch, tmp_path):
    (tmp_path / "a.png").write_bytes(b"\x89PNG\r\n\x1a\n")
    monkeypatch.setenv("LOCAL_ASSET_BASE_URL", "https://pf.up.railway.app")
    monkeypatch.setenv("LOCAL_ASSET_DIR", str(tmp_path))
    import config
    from agent.tools import local_assets

    importlib.reload(config)
    importlib.reload(local_assets)
    got = local_assets.local_asset_url_to_bytes("https://pf.up.railway.app/local-assets/a.png")
    assert got is not None and got[1] == "image/png"
    # a different host must NOT be treated as ours
    assert local_assets.local_asset_url_to_bytes("https://evil.example/local-assets/a.png") is None
    # traversal still blocked
    assert local_assets.local_asset_url_to_bytes("https://pf.up.railway.app/local-assets/../x") is None
