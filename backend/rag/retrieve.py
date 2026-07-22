"""
RAG Pipeline — retrieve relevant nutrition knowledge chunks from Milvus.
"""
from __future__ import annotations
from backend.services import watsonx_client, milvus_client
from backend.config import get_settings

settings = get_settings()


def retrieve(
    query: str,
    top_k: int | None = None,
    disease_filter: str | None = None,
    source_filter: str | None = None,
) -> list[dict]:
    """Embed the query and retrieve top-k semantically similar chunks."""
    k = top_k or settings.RAG_TOP_K
    q_vec = watsonx_client.embed_query(query)
    hits = milvus_client.search(
        query_vector=q_vec,
        top_k=k,
        source_filter=source_filter,
        disease_filter=disease_filter,
    )
    # Filter below confidence threshold
    return [h for h in hits if h["score"] >= settings.RAG_SIMILARITY_THRESHOLD]


def build_context_block(hits: list[dict]) -> tuple[str, list[str]]:
    """
    Returns (context_string, sources_list).
    context_string is formatted for injection into Granite prompts.
    """
    if not hits:
        return "", []

    lines = []
    sources = []
    for i, hit in enumerate(hits, 1):
        label = f"[SOURCE {i}: {hit['source']}]"
        lines.append(f"{label}\n{hit['text']}")
        src_ref = f"{hit['source']} (score={hit['score']})"
        if src_ref not in sources:
            sources.append(src_ref)

    return "\n\n".join(lines), sources
