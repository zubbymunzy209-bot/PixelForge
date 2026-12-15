from types import SimpleNamespace

from uploaded_assets.store import infer_local_asset_base_url


def fake_ws(headers: dict[str, str], scheme: str = "ws", netloc: str = "internal:8080"):
    return SimpleNamespace(headers=headers, url=SimpleNamespace(scheme=scheme, netloc=netloc))


def test_railway_style_forwarded_headers_give_public_https_url():
    ws = fake_ws({"host": "internal:8080", "x-forwarded-host": "pf.up.railway.app", "x-forwarded-proto": "https"})
    assert infer_local_asset_base_url(ws) == "https://pf.up.railway.app"  # type: ignore[arg-type]


def test_secure_websocket_scheme_maps_to_https():
    ws = fake_ws({"host": "pf.up.railway.app"}, scheme="wss", netloc="pf.up.railway.app")
    assert infer_local_asset_base_url(ws) == "https://pf.up.railway.app"  # type: ignore[arg-type]
