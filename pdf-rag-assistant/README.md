# Document Search Engine

This package provides the document ingestion, chunking, embedding, retrieval, and optional answer-generation logic used by the main application.

## What It Includes

- PDF text extraction
- Chunking and indexing
- Semantic and keyword retrieval
- Optional answer generation through a configured provider
- Local fallback behavior when optional dependencies are missing

## Layout

```text
pdf-rag-assistant/
├── app.py
├── config.py
├── main.py
├── models/
├── rag/
├── scripts/
├── utils/
├── requirements.txt
└── .env.example
```

## Environment Variables

- `USE_LLM`: set to `true` to enable answer generation
- `LLM_PROVIDER`: `openai` or `gemini`
- `OPENAI_API_KEY`: required for OpenAI-backed answers
- `GEMINI_API_URL`: required for Gemini-compatible requests
- `GEMINI_API_KEY`: required for Gemini-compatible requests

## Local Run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
.venv/bin/streamlit run app.py
```

## Notes

- The package can run in a search-only mode without any answer-generation keys.
- ChromaDB is optional; the code falls back to an in-memory collection when needed.
- This directory is used by the backend service in the repository root.
