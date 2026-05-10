try:
    import chromadb
    CHROMADB_AVAILABLE = True
except Exception:
    chromadb = None
    CHROMADB_AVAILABLE = False

from rag.pdf_loader import load_pdf
from utils.embeddings import get_embedding
import math
import os


def _init_collection():
    """Initialize a Chroma collection if available, otherwise provide a
    lightweight in-memory fallback collection with `add`, `get`, and `query`.
    This keeps the app functional fully offline even if Chroma isn't installed.
    """
    if CHROMADB_AVAILABLE:
        try:
            client = chromadb.Client()
            return client.get_or_create_collection(name="pdf_docs")
        except Exception:
            # Fall through to in-memory fallback
            pass

    # In-memory fallback collection
    class InMemoryCollection:
        def __init__(self):
            self.docs = []
            self.embeddings = []
            self.ids = []
            self.metadatas = []

        def add(self, documents, metadatas, ids, embeddings):
            # Debug: print what is being added to the in-memory collection
            try:
                print(f"InMemoryCollection.add: adding {len(documents)} documents, ids={ids}")
            except Exception:
                pass
            self.docs.extend(documents)
            self.metadatas.extend(metadatas)
            self.ids.extend(ids)
            self.embeddings.extend(embeddings)

        def get(self, include=None):
            out = {}
            out["documents"] = [self.docs]
            out["metadatas"] = [self.metadatas]
            out["ids"] = [self.ids]
            out["embeddings"] = [self.embeddings]
            return out

        def query(self, query_embeddings, n_results=3, include=None):
            def cosine(a, b):
                dot = sum(x * y for x, y in zip(a, b))
                na = math.sqrt(sum(x * x for x in a))
                nb = math.sqrt(sum(x * x for x in b))
                if na == 0 or nb == 0:
                    return 0.0
                return dot / (na * nb)

            results_docs = []
            results_dist = []
            results_meta = []
            for q in query_embeddings:
                sims = []
                for emb, doc, meta in zip(self.embeddings, self.docs, self.metadatas):
                    sims.append((cosine(q, emb), doc, meta))
                sims.sort(key=lambda x: x[0], reverse=True)
                top = sims[:n_results]
                docs = [d for s, d, m in top]
                metas = [m for s, d, m in top]
                # distance = 1 - similarity (cosine)
                distances = [1.0 - s for s, d, m in top]
                results_docs.append(docs)
                results_dist.append(distances)
                results_meta.append(metas)
            return {"documents": results_docs, "distances": results_dist, "metadatas": results_meta}

    return InMemoryCollection()


collection = _init_collection()


def chunk_text(text: str, chunk_size: int = 400, overlap: int = 100):
    chunks = []
    start = 0
    text_len = len(text)
    while start < text_len:
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start = start + chunk_size - overlap
        if start >= text_len:
            break
    return chunks


def ingest_pdf(file_path: str, source_name: str | None = None):
    text = load_pdf(file_path)
    if not text:
        return
    chunks = chunk_text(text)
    added_ids = []
    source_label = source_name or os.path.basename(file_path)

    for i, chunk in enumerate(chunks):
        try:
            emb = get_embedding(chunk)
        except Exception:
            # If embedding generation fails for a chunk, skip it but continue
            # indexing other chunks. This prevents a single model error from
            # crashing the whole ingestion pipeline.
            continue

        uid = f"{file_path}-{i}"
        try:
            collection.add(
                documents=[chunk],
                metadatas=[{"source": file_path, "source_name": source_label, "chunk_index": i + 1}],
                ids=[uid],
                embeddings=[emb]
            )
            added_ids.append(uid)
        except Exception:
            # If the underlying collection (Chroma or fallback) raises,
            # skip and continue.
            continue

    return added_ids


def ingest_text(text: str, source: str = "inline"):
    """Ingest raw text (useful for small demo documents or tests)."""
    if not text:
        return
    chunks = chunk_text(text)
    print(f"ingest_text: created {len(chunks)} chunks from source={source}")
    added_ids = []

    for i, chunk in enumerate(chunks):
        try:
            emb = get_embedding(chunk)
        except Exception as e:
            print(f"ingest_text: embedding failed for chunk {i}: {e}")
            continue

        uid = f"{source}-{i}"
        try:
            collection.add(
                documents=[chunk],
                metadatas=[{"source": source}],
                ids=[uid],
                embeddings=[emb]
            )
            added_ids.append(uid)
            print(f"ingest_text: added chunk {i} uid={uid}")
        except Exception as e:
            print(f"ingest_text: collection.add failed for uid={uid}: {e}")
            continue

    return added_ids
