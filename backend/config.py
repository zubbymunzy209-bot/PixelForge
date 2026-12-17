import os


def _env_bool(name: str, default: bool = False) -> bool:
    """Parse a boolean env var. Unlike bool(os.environ.get(...)), the string
    "false" or "0" is correctly treated as False."""
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, default))
    except (TypeError, ValueError):
        return default


NUM_VARIANTS = 1
NUM_VARIANTS_VIDEO = 2

# LLM-related
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", None)
# OpenRouter takes precedence for the OpenAI-compatible model slots.
OPENAI_API_KEY = OPENROUTER_API_KEY or os.environ.get("OPENAI_API_KEY", None)
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", None)
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", None)
OPENAI_BASE_URL = (
    "https://openrouter.ai/api/v1"
    if OPENROUTER_API_KEY
    else os.environ.get("OPENAI_BASE_URL", None)
)

# Image generation (optional)
REPLICATE_API_KEY = os.environ.get("REPLICATE_API_KEY", None)

# Debugging-related
IS_DEBUG_ENABLED = _env_bool("IS_DEBUG_ENABLED")
DEBUG_DIR = os.environ.get("DEBUG_DIR", "")

# When enabled, every LLM request is written to run_logs/prompt_reports as a
# JSON report viewable at /evals/prompt-reports.
# Hard per-generation spend ceiling; a run that would continue past this is
# aborted. Applies per variant/eval run. Unpriced models are not bounded.
GENERATION_MAX_COST_USD = 3.0

PROMPT_REPORTS_ENABLED = os.environ.get(
    "PROMPT_REPORTS_ENABLED", ""
).strip().lower() in {"1", "true", "yes", "on"}
LOCAL_ASSET_DIR = os.environ.get(
    "LOCAL_ASSET_DIR", os.path.join(os.path.dirname(__file__), "local_assets")
)
# Base URL the backend serves /local-assets from. The live (websocket) path
# infers this per-request; the evals path has no request, so it uses this.
# On Railway, RAILWAY_PUBLIC_DOMAIN is injected automatically, so the default
# is correct there without any configuration. Locally it falls back to loopback.
_RAILWAY_DOMAIN = os.environ.get("RAILWAY_PUBLIC_DOMAIN", "").strip()
LOCAL_ASSET_BASE_URL = os.environ.get("LOCAL_ASSET_BASE_URL") or (
    f"https://{_RAILWAY_DOMAIN}" if _RAILWAY_DOMAIN else "http://127.0.0.1:7001"
)

# Set to True when running in production (on the hosted version)
# Used as a feature flag to enable or disable certain features
IS_PROD = _env_bool("IS_PROD")


# --- PixelForge deployment settings ---------------------------------------
# Comma-separated list of browser origins allowed to call this backend (CORS
# and WebSocket). Example: "https://pixelforge.pages.dev,http://localhost:5173".
# Use "*" only for throwaway local experiments.
CORS_ORIGINS = [
    o.strip().rstrip("/")
    for o in os.environ.get(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if o.strip()
]

# Developer/eval routes read server folders, spend API credits and delete
# files. They are disabled unless explicitly enabled (local development only).
ENABLE_DEV_ROUTES = _env_bool("ENABLE_DEV_ROUTES")

# Upload limits enforced server-side (decoded bytes).
MAX_IMAGE_BYTES = _env_int("MAX_IMAGE_BYTES", 20 * 1024 * 1024)
MAX_VIDEO_BYTES = _env_int("MAX_VIDEO_BYTES", 20 * 1024 * 1024)
MAX_INPUT_FILES = _env_int("MAX_INPUT_FILES", 5)

# Origin patterns may use "*" as a subdomain wildcard, which is useful for
# Cloudflare Pages preview deployments: "https://*.pixelforge.pages.dev".

# Safety net for internet-facing deployments.
if IS_PROD and all(
    ("localhost" in o or "127.0.0.1" in o) for o in CORS_ORIGINS
):
    print(
        "WARNING: IS_PROD=true but CORS_ORIGINS only lists localhost. "
        "Set CORS_ORIGINS to your Cloudflare Pages domain or the frontend "
        "will be blocked."
    )
