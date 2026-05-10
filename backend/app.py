import os
import sys
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

ROOT = os.path.dirname(os.path.dirname(__file__))
PDF_RAG_PATH = os.path.join(ROOT, 'pdf-rag-assistant')
if PDF_RAG_PATH not in sys.path:
    sys.path.insert(0, PDF_RAG_PATH)

try:
    import main as rag_main
    from rag.ingest import ingest_pdf
    from rag.retrieve import search
except Exception:
    # Import errors will be surfaced at runtime; return safe defaults in endpoints
    rag_main = None
    ingest_pdf = None
    search = None

app = FastAPI(title="PDF RAG API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    return {"status": "ok"}


class SearchReq(BaseModel):
    query: str
    mode: str = "Semantic"
    top_k: int = 3
    source: str | None = None


class AnswerReq(BaseModel):
    query: str


@app.post('/upload')
async def upload_file(file: UploadFile = File(...)):
    path = os.path.join('/tmp', file.filename)
    with open(path, 'wb') as f:
        f.write(await file.read())
    try:
        if ingest_pdf is None:
            return {"status": "error", "detail": "Ingest function not available"}
        added = ingest_pdf(path, source_name=file.filename)
        # If the ingest function returns added ids, report them; otherwise return ok
        if isinstance(added, list):
            return {"status": "ok", "added": added}
        return {"status": "ok"}
    except Exception as e:
        return {"status": "error", "detail": str(e)}


@app.post('/search')
async def do_search(req: SearchReq):
    try:
        if search is None:
            return {"documents": [], "error": "Search function not available"}
        res = search(req.query, mode=req.mode, top_k=req.top_k, source=req.source)
        return res
    except Exception as e:
        return {"documents": [], "error": str(e)}


@app.post('/answer')
async def do_answer(req: AnswerReq):
    try:
        if rag_main is None:
            return {"answer": "LLM/answer not configured", "sources": [], "confidence": 0.0}
        return rag_main.answer_query(req.query)
    except Exception as e:
        return {"answer": f"Error: {str(e)}", "sources": [], "confidence": 0.0}


@app.post('/ingest_text')
async def ingest_text_endpoint(body: dict):
    """Ingest raw text (useful for demos). Expects JSON: {"text": "...", "source": "name"}"""
    text = body.get('text')
    source = body.get('source', 'inline')
    try:
        from rag.ingest import ingest_text
    except Exception:
        return {"status": "error", "detail": "ingest_text not available"}

    try:
        added = ingest_text(text, source=source)
        # Try to surface collection diagnostics so callers can verify state
        try:
            from rag.ingest import collection
            coll = collection.get(include=["documents", "metadatas"]) if collection is not None else None
        except Exception:
            coll = None

        resp = {"status": "ok"}
        if isinstance(added, list):
            resp["added"] = added
        if coll is not None:
            # include counts and a small preview
            docs = coll.get("documents") if isinstance(coll, dict) else None
            try:
                # coll structure can be nested lists for the fallback
                doc_list = []
                if isinstance(coll.get("documents"), list):
                    if len(coll.get("documents")) and isinstance(coll.get("documents")[0], list):
                        doc_list = coll.get("documents")[0]
                    else:
                        doc_list = coll.get("documents")
                resp["collection_count"] = len(doc_list)
                resp["collection_preview"] = doc_list[:3]
            except Exception:
                pass

        return resp
    except Exception as e:
        return {"status": "error", "detail": str(e)}


@app.get('/debug_collection')
async def debug_collection():
    try:
        from rag.ingest import collection
    except Exception:
        return {"available": False, "detail": "collection import failed"}

    try:
        coll = collection.get(include=["documents", "metadatas"]) if collection is not None else None
        # normalize to counts
        doc_list = []
        if isinstance(coll, dict):
            docs_raw = coll.get("documents", [])
            if docs_raw and isinstance(docs_raw[0], list):
                doc_list = docs_raw[0]
            else:
                doc_list = docs_raw
            return {"available": True, "count": len(doc_list), "preview": doc_list[:5]}
        return {"available": True, "count": None}
    except Exception as e:
        return {"available": False, "detail": str(e)}
