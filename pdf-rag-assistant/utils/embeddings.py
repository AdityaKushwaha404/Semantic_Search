"""
Local embedding utilities using sentence-transformers.
"""
from typing import List

try:
    from sentence_transformers import SentenceTransformer
except Exception:
    SentenceTransformer = None

_model = None


def _load_model(name: str = "all-MiniLM-L6-v2"):
    global _model
    if _model is None:
        if SentenceTransformer is None:
            # sentence-transformers isn't installed; use fallback embedding
            _model = None
        else:
            try:
                _model = SentenceTransformer(name)
            except Exception:
                # If loading the model fails (for example missing pytorch
                # or incompatible versions), fall back to the deterministic
                # lightweight embedding so the demo remains usable.
                _model = None
    return _model


def get_embedding(text: str) -> List[float]:
    """Return a dense vector embedding for the given text as a list.

    Uses a local sentence-transformers model.
    """
    model = _load_model()
    if model is not None:
        emb = model.encode(text)
        return emb.tolist()

    # Simple deterministic fallback embedding: map characters into a fixed
    # dimensional vector (128) using their code points. This is NOT a
    # semantic-quality embedding but allows indexing and demo searches to
    # function without heavy dependencies.
    dim = 128
    vec = [0.0] * dim
    for i, ch in enumerate(text):
        idx = ord(ch) % dim
        vec[idx] += (i + 1) * (ord(ch) % 31 + 1)

    # normalize
    norm = sum(x * x for x in vec) ** 0.5
    if norm == 0:
        return [0.0] * dim
    return [x / norm for x in vec]
