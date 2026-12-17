from fastapi import APIRouter
from pydantic import BaseModel

from config import (
    ANTHROPIC_API_KEY,
    GEMINI_API_KEY,
    OPENAI_API_KEY,
    OPENAI_BASE_URL,
    OPENROUTER_API_KEY,
    REPLICATE_API_KEY,
)

router = APIRouter()


class ProviderStatus(BaseModel):
    openai: bool
    openrouter: bool
    anthropic: bool
    gemini: bool
    replicate: bool
    openai_custom_base_url: bool


@router.get("/api/providers", response_model=ProviderStatus)
async def get_providers() -> ProviderStatus:
    """Which providers the *server* has credentials for.

    Returns booleans only; key values are never sent to the client."""
    return ProviderStatus(
        openai=bool(OPENAI_API_KEY) and not bool(OPENROUTER_API_KEY),
        openrouter=bool(OPENROUTER_API_KEY),
        anthropic=bool(ANTHROPIC_API_KEY),
        gemini=bool(GEMINI_API_KEY),
        replicate=bool(REPLICATE_API_KEY),
        openai_custom_base_url=bool(OPENAI_BASE_URL),
    )
