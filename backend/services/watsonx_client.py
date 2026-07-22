"""
IBM watsonx.ai client — Granite model calls via ibm-watsonx-ai SDK.
"""
from __future__ import annotations
import json
import re
from typing import Any
from ibm_watsonx_ai import APIClient, Credentials
from ibm_watsonx_ai.foundation_models import ModelInference
from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams
from backend.config import get_settings

settings = get_settings()


def _get_client() -> APIClient:
    creds = Credentials(
        url=settings.WATSONX_URL,
        api_key=settings.WATSONX_API_KEY,
    )
    return APIClient(credentials=creds, project_id=settings.WATSONX_PROJECT_ID)


def _model(model_id: str) -> ModelInference:
    return ModelInference(
        model_id=model_id,
        credentials=Credentials(url=settings.WATSONX_URL, api_key=settings.WATSONX_API_KEY),
        project_id=settings.WATSONX_PROJECT_ID,
    )


# ── Generic text generation ───────────────────────────────────────────────────
def generate(
    prompt: str,
    model_id: str | None = None,
    max_tokens: int = 1024,
    temperature: float = 0.2,
    stop_sequences: list[str] | None = None,
) -> str:
    model_id = model_id or settings.GRANITE_MAIN_MODEL
    m = _model(model_id)
    params: dict[str, Any] = {
        GenParams.MAX_NEW_TOKENS: max_tokens,
        GenParams.TEMPERATURE: temperature,
        GenParams.REPETITION_PENALTY: 1.1,
    }
    if stop_sequences:
        params[GenParams.STOP_SEQUENCES] = stop_sequences
    result = m.generate_text(prompt=prompt, params=params)
    return result.strip()


# ── JSON-enforced generation ──────────────────────────────────────────────────
def generate_json(
    prompt: str,
    model_id: str | None = None,
    max_tokens: int = 2048,
) -> dict | list:
    """Generate and parse a JSON response. Raises ValueError on parse failure."""
    raw = generate(prompt, model_id=model_id, max_tokens=max_tokens, temperature=0.1)
    # Extract JSON block if wrapped in markdown
    match = re.search(r"```(?:json)?\s*([\s\S]+?)\s*```", raw)
    json_str = match.group(1) if match else raw
    return json.loads(json_str)


# ── Embeddings ────────────────────────────────────────────────────────────────
def embed(texts: list[str]) -> list[list[float]]:
    """Return embedding vectors for a list of texts."""
    m = _model(settings.GRANITE_EMBED_MODEL)
    result = m.embed_documents(texts=texts)
    return result


def embed_query(text: str) -> list[float]:
    return embed([text])[0]
