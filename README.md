# SemantiQ Document Search Platform

SemantiQ is a document search and retrieval platform for uploading PDFs, indexing their contents, and finding relevant passages with semantic or keyword search. The repository contains a FastAPI backend, a Next.js frontend, and a lightweight document-processing engine for local demos and deployment.

## What This Project Does

This project lets a user upload a PDF, break it into searchable chunks, store the chunks in a vector-backed collection, and query the uploaded content through a web interface. It is designed to be practical for demos, hackathons, and small internal knowledge bases.

## High-Level Flow

PDF upload -> text extraction -> chunking -> embeddings -> retrieval -> ranked results in the UI

## Tech Stack

- Backend: FastAPI, Uvicorn, Python
- Frontend: Next.js, React, Tailwind CSS
- Document processing: PyPDF, sentence-transformers, optional ChromaDB fallback
- Integrations: optional OpenAI or Gemini-compatible answer generation

## Repository Structure

```text
.
├── backend/
│   ├── app.py
│   ├── requirements.txt
│   └── start.sh
├── pdf-rag-assistant/
│   ├── app.py
│   ├── main.py
│   ├── config.py
│   ├── models/
│   ├── rag/
│   └── utils/
├── web/
│   ├── pages/
│   ├── app/
│   ├── components/
│   └── styles/
├── scripts/
│   ├── evaluate_search.py
│   └── test_search.py
├── render.yaml
└── README.md
```

## Folder Guide

### `backend/`
FastAPI service that exposes `/upload`, `/search`, `/answer`, `/ingest_text`, and `/health`. This is the service you deploy on Render.

### `web/`
Next.js frontend and API proxy layer. It sends search and upload requests to the backend and renders the document search UI.

### `pdf-rag-assistant/`
Standalone document-search package used by the backend. It contains the ingestion, retrieval, embedding, and optional answer-generation logic.

### `scripts/`
Small utility scripts for local evaluation and smoke testing.

## Local Setup

### Prerequisites

- Python 3.10 or newer
- Node.js 18 or newer
- npm

### Backend Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
```

### Frontend Installation

```bash
cd web
npm install
cd ..
```

## Run Locally

### Start the backend

```bash
source .venv/bin/activate
uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000
```

### Start the frontend

```bash
cd web
npm run dev
```

### Run both together

```bash
make dev
```

## Environment Variables

### Backend

- `USE_LLM`: optional, set to `true` to enable answer generation
- `LLM_PROVIDER`: optional, `openai` or `gemini`
- `OPENAI_API_KEY`: required only if `LLM_PROVIDER=openai` and `USE_LLM=true`
- `GEMINI_API_URL`: required only if `LLM_PROVIDER=gemini` and `USE_LLM=true`
- `GEMINI_API_KEY`: required only if `LLM_PROVIDER=gemini` and `USE_LLM=true`

### Frontend

- `BACKEND_URL`: backend base URL used by the Next.js proxy routes
- `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY`: Clerk publishable key
- `NEXT_PUBLIC_CLERK_FRONTEND_API`: Clerk frontend API value used by the current UI

## How the App Works

1. A PDF is uploaded through the web UI.
2. The backend extracts text and splits it into chunks.
3. Chunks are embedded and stored in the collection.
4. A query is sent to the backend using semantic or keyword mode.
5. The frontend displays the most relevant passages and relevance scores.

## Non-Technical Summary

If you are not technical, think of this project as a search system for PDFs. You upload a file, ask a question, and the app finds the most relevant sections in that document so you do not need to read the whole file manually.

## Deployment

### Backend on Render

1. Push the repository to GitHub.
2. In Render, create a new Web Service from the repository.
3. Set the root directory to the repository root.
4. Set the build command to `pip install -r backend/requirements.txt`.
5. Set the start command to `bash backend/start.sh`.
6. Set the health check path to `/health`.
7. Use Python 3.11 or newer.
8. Add backend environment variables if you want answer generation enabled.

### Render Environment Variables

- `USE_LLM=false` for a basic search-only deployment.
- `USE_LLM=true` only if you also configure the matching provider settings.
- Keep provider API keys secret in Render environment settings.

### Frontend After Backend Deployment

1. Deploy the `web/` app separately on Vercel or another Node host.
2. Set `BACKEND_URL` to the Render service URL.
3. Redeploy the frontend so the API proxy points to the live backend.

## Validation and Utility Scripts

```bash
source .venv/bin/activate
python scripts/evaluate_search.py
```

This runs a small semantic-versus-keyword comparison on the included demo content.

## Notes

- The backend exposes a `/health` endpoint for uptime checks.
- The frontend proxies requests through Next.js API routes, so the browser does not talk to the backend directly.
- For production, do not use `--reload` on the backend.
