# Load environment variables first
from dotenv import load_dotenv

load_dotenv()


from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import CORS_ORIGINS, ENABLE_DEV_ROUTES, IS_DEBUG_ENABLED
from security import cors_origin_regex, exact_origins
from routes import (
    capabilities,
    providers,
    screenshot,
    generate_code,
    home,
    evals,
    export,
    design_systems,
    prompt_reports,
    agent_runs,
    eval_sets,
)
from uploaded_assets import configure_uploaded_asset_routes

app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)
configure_uploaded_asset_routes(app)


@app.on_event("startup")
async def log_debug_mode() -> None:
    debug_status = "ENABLED" if IS_DEBUG_ENABLED else "DISABLED"
    print(f"Backend startup complete. Debug mode is {debug_status}.")


@app.on_event("startup")
async def probe_screenshot_preview_on_startup() -> None:
    # Detect (and warm up) headless Chromium so the screenshot_preview tool is
    # only offered when it can actually run. Logs the outcome.
    from preview_screenshot import probe_screenshot_preview

    await probe_screenshot_preview()

# Configure CORS settings
app.add_middleware(
    CORSMiddleware,
    allow_origins=(
        ["*"] if "*" in CORS_ORIGINS else exact_origins(CORS_ORIGINS)
    ),
    allow_origin_regex=cors_origin_regex(CORS_ORIGINS),
    # No cookies/credentials are used, so credentialed CORS stays off.
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add routes
app.include_router(generate_code.router)
app.include_router(screenshot.router)
app.include_router(home.router)
app.include_router(capabilities.router)
app.include_router(providers.router)
app.include_router(export.router)
app.include_router(design_systems.router)

# Developer-only routes: they read arbitrary server folders, spend API credits
# and delete files, and have no authentication. Off unless explicitly enabled.
if ENABLE_DEV_ROUTES:
    print("WARNING: ENABLE_DEV_ROUTES is on; do not expose this to the internet.")
    app.include_router(evals.router)
    app.include_router(prompt_reports.router)
    app.include_router(agent_runs.router)
    app.include_router(eval_sets.router)
