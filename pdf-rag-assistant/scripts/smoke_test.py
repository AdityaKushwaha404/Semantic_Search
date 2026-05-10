import json, time, math, hashlib

# Try to use the project's local embedding util; fall back to a hash-based vector.
try:
    from utils.embeddings import get_embedding as real_get_embedding
    def get_embedding(text):
        return real_get_embedding(text)
    USING_REAL = True
except Exception as e:
    USING_REAL = False
    def get_embedding(text):
        # deterministic hash-based pseudo-embedding (length 128)
        h = hashlib.sha256(text.encode('utf-8')).digest()
        vec = [((b % 128) / 128.0) for b in h]
        return vec

# In-memory collection
class InMemoryCollection:
    def __init__(self):
        self.docs = []
        self.embeddings = []
        self.ids = []
        self.metadatas = []

    def add(self, documents, metadatas, ids, embeddings):
        self.docs.extend(documents)
        self.metadatas.extend(metadatas)
        self.ids.extend(ids)
        self.embeddings.extend(embeddings)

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
        for q in query_embeddings:
            sims = []
            for emb, doc in zip(self.embeddings, self.docs):
                sims.append((cosine(q, emb), doc))
            sims.sort(key=lambda x: x[0], reverse=True)
            top = sims[:n_results]
            docs = [d for s, d in top]
            distances = [1.0 - s for s, d in top]
            results_docs.append(docs)
            results_dist.append(distances)
        return {"documents": results_docs, "distances": results_dist}

sample_text = (
    "Machine learning enables computers to learn from data. "
    "Transformers are a family of models that perform well on NLP tasks. "
    "Embedding models map text to vectors for semantic search. "
    "This document discusses embeddings, transformers, and AI applications."
)

# Simple chunker

def chunk_text(text, chunk_size=200, overlap=50):
    chunks = []
    start = 0
    L = len(text)
    while start < L:
        end = start + chunk_size
        chunks.append(text[start:end])
        start = max(start + chunk_size - overlap, end)
        if start >= L:
            break
    return chunks

col = InMemoryCollection()
chunks = chunk_text(sample_text)
ids = []
for i, chunk in enumerate(chunks):
    emb = get_embedding(chunk)
    uid = f"test-{int(time.time())}-{i}"
    col.add(documents=[chunk], metadatas=[{"source":"inline"}], ids=[uid], embeddings=[emb])
    ids.append(uid)

print('Using real sentence-transformers:', USING_REAL)
print('Indexed ids:', ids)

# Semantic search
q = 'Tell me about embeddings and transformers'
q_emb = get_embedding(q)
res = col.query(query_embeddings=[q_emb], n_results=3)
print('\nSemantic search results:')
print(json.dumps(res, indent=2))

# Keyword search
kw = 'transformers'
kw_matches = [d for d in col.docs if kw.lower() in d.lower()]
kw_res = {"documents": [kw_matches], "distances": [[0.0 for _ in kw_matches]]}
print('\nKeyword search results:')
print(json.dumps(kw_res, indent=2))
