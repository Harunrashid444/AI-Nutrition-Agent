"""
Milvus vector database client for the RAG pipeline.
"""
from __future__ import annotations
from typing import Optional
from pymilvus import (
    connections, Collection, CollectionSchema, FieldSchema, DataType,
    utility, MilvusException,
)
from backend.config import get_settings

settings = get_settings()

COLLECTION = settings.MILVUS_COLLECTION
DIM = 768  # slate-125m embedding dimension


def _connect():
    if not connections.has_connection("default"):
        connections.connect(
            alias="default",
            host=settings.MILVUS_HOST,
            port=settings.MILVUS_PORT,
        )


def get_or_create_collection() -> Collection:
    _connect()
    if utility.has_collection(COLLECTION):
        return Collection(COLLECTION)

    fields = [
        FieldSchema("id",        DataType.INT64,       is_primary=True, auto_id=True),
        FieldSchema("doc_id",    DataType.VARCHAR,     max_length=64),
        FieldSchema("source",    DataType.VARCHAR,     max_length=32),
        FieldSchema("category",  DataType.VARCHAR,     max_length=64),
        FieldSchema("disease_tag",DataType.VARCHAR,    max_length=128),
        FieldSchema("text",      DataType.VARCHAR,     max_length=4096),
        FieldSchema("embedding", DataType.FLOAT_VECTOR,dim=DIM),
    ]
    schema = CollectionSchema(fields, description="Nutrition knowledge base")
    col = Collection(COLLECTION, schema)
    col.create_index(
        "embedding",
        {"metric_type": "COSINE", "index_type": "HNSW", "params": {"M": 16, "efConstruction": 200}},
    )
    col.load()
    return col


def insert_chunks(chunks: list[dict]) -> int:
    """
    chunks: list of {"doc_id":str, "source":str, "category":str,
                      "disease_tag":str, "text":str, "embedding":list[float]}
    """
    col = get_or_create_collection()
    col.insert([
        [c["doc_id"]     for c in chunks],
        [c["source"]     for c in chunks],
        [c["category"]   for c in chunks],
        [c["disease_tag"]for c in chunks],
        [c["text"]       for c in chunks],
        [c["embedding"]  for c in chunks],
    ])
    col.flush()
    return len(chunks)


def search(
    query_vector: list[float],
    top_k: int = 5,
    source_filter: Optional[str] = None,
    disease_filter: Optional[str] = None,
) -> list[dict]:
    col = get_or_create_collection()
    expr_parts = []
    if source_filter:
        expr_parts.append(f'source == "{source_filter}"')
    if disease_filter:
        expr_parts.append(f'disease_tag like "%{disease_filter}%"')
    expr = " && ".join(expr_parts) if expr_parts else None

    results = col.search(
        data=[query_vector],
        anns_field="embedding",
        param={"metric_type": "COSINE", "params": {"ef": 200}},
        limit=top_k,
        expr=expr,
        output_fields=["doc_id", "source", "category", "disease_tag", "text"],
    )
    hits = []
    for hit in results[0]:
        hits.append({
            "score":       round(hit.score, 4),
            "text":        hit.entity.get("text"),
            "source":      hit.entity.get("source"),
            "category":    hit.entity.get("category"),
            "disease_tag": hit.entity.get("disease_tag"),
            "doc_id":      hit.entity.get("doc_id"),
        })
    return hits
