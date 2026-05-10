from rag.ingest import collection
from utils.embeddings import get_embedding
from typing import Dict
import math
import re


def _flatten(items):
    if items and isinstance(items, list) and len(items) > 0 and isinstance(items[0], list):
        return items[0]
    return items or []


def _meta_source(meta: dict | None) -> str:
    if not isinstance(meta, dict):
        return ''
    s1 = str(meta.get('source', '') or '').lower()
    s2 = str(meta.get('source_name', '') or '').lower()
    return f"{s1} {s2}".strip()


def keyword_search(query: str, docs: list, metadatas: list | None = None, top_k: int = 3):
    """Simple substring-based keyword search. Returns matching docs and preserves metadata when available."""
    q = query.lower().strip()
    matches = []
    metas = []
    for i, d in enumerate(docs):
        if q == '':
            continue
        # Match against document text or the metadata 'source' field when available
        meta_src = ''
        if metadatas and i < len(metadatas):
            try:
                meta_src = str(metadatas[i].get('source', '')).lower() if isinstance(metadatas[i], dict) else str(metadatas[i]).lower()
            except Exception:
                meta_src = ''

    # Tokenize the query to support partial/keyword matches (e.g., 'who is the candidate' -> 'candidate')
    tokens = re.findall(r"\w+", q)
    for i, d in enumerate(docs):
        if not d:
            continue
        # metadata source string if present
        meta_src = ''
        if metadatas and i < len(metadatas):
            try:
                meta_src = str(metadatas[i].get('source', '')).lower() if isinstance(metadatas[i], dict) else str(metadatas[i]).lower()
            except Exception:
                meta_src = ''

        text_low = (d or '').lower()

        # direct phrase match
        matched = q in text_low or (meta_src and q in meta_src)

        # token matches (ignore very short tokens)
        if not matched and tokens:
            for t in tokens:
                if len(t) < 3:
                    continue
                if t in text_low or (meta_src and t in meta_src):
                    matched = True
                    break

        if matched:
            matches.append(d)
            if metadatas:
                metas.append(metadatas[i])
            else:
                metas.append({})

    # distances are zeros for exact keyword matches; keep metadatas aligned
    matches = matches[:top_k]
    metas = metas[:top_k]
    return {"documents": [matches], "distances": [[0.0 for _ in matches]], "metadatas": [metas]}


def _semantic_rank(query: str, docs: list, metas: list, embeddings: list, top_k: int = 3) -> Dict:
    q_emb = get_embedding(query)

    def cosine(a, b):
        dot = sum(x * y for x, y in zip(a, b))
        na = math.sqrt(sum(x * x for x in a))
        nb = math.sqrt(sum(x * x for x in b))
        if na == 0 or nb == 0:
            return 0.0
        return dot / (na * nb)

    ranked = []
    for i, doc in enumerate(docs):
        if not doc:
            continue
        emb = embeddings[i] if i < len(embeddings) else None
        if not emb:
            continue
        sim = cosine(q_emb, emb)
        dist = 1.0 - sim
        sim_norm = (max(min(sim, 1.0), -1.0) + 1.0) / 2.0
        ranked.append((dist, sim_norm, doc, metas[i] if i < len(metas) else {}))

    ranked.sort(key=lambda x: x[0])
    top = ranked[:top_k]

    return {
        "documents": [[x[2] for x in top]],
        "distances": [[x[0] for x in top]],
        "metadatas": [[x[3] for x in top]],
        "similarities": [[x[1] for x in top]],
    }


def search(query: str, mode: str = "Semantic", top_k: int = 3, source: str | None = None) -> Dict:
    all_docs = collection.get(include=["documents", "metadatas", "embeddings"]) or {}
    docs = _flatten(all_docs.get("documents", []))
    metas = _flatten(all_docs.get("metadatas", []))
    embs = _flatten(all_docs.get("embeddings", []))

    # Optional source filtering to scope search to an uploaded document.
    if source:
        s = source.lower().strip()
        filtered_docs = []
        filtered_metas = []
        filtered_embs = []
        for i, d in enumerate(docs):
            m = metas[i] if i < len(metas) else {}
            src_text = _meta_source(m)
            if s and s in src_text:
                filtered_docs.append(d)
                filtered_metas.append(m)
                if i < len(embs):
                    filtered_embs.append(embs[i])
        docs, metas, embs = filtered_docs, filtered_metas, filtered_embs

    if mode == "Keyword":
        return keyword_search(query, docs, metas, top_k=top_k)

    if source:
        # Semantic ranking over source-filtered docs.
        return _semantic_rank(query, docs, metas, embs, top_k=top_k)

    # Semantic search using local embeddings
    q_emb = get_embedding(query)
    results = collection.query(
        query_embeddings=[q_emb],
        n_results=top_k,
        include=["documents", "distances"]
    )

    # Normalize distances -> similarity in [-1,1] then map to [0,1]
    docs = results.get("documents", [[]])[0]
    distances = results.get("distances", [[]])[0]

    similarities = []
    for d in distances:
        # distances from Chroma/in-memory are expected to be (1 - cosine_similarity)
        # so similarity = 1 - distance -> cosine similarity in [-1,1]
        sim = 1.0 - d
        # clamp
        sim = max(min(sim, 1.0), -1.0)
        # normalize to [0,1] for display
        sim_norm = (sim + 1.0) / 2.0
        similarities.append(sim_norm)

    results["similarities"] = [similarities]
    return results
