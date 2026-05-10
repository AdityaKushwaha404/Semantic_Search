# Document Search Engine

This package provides the document ingestion, chunking, embedding, retrieval, and optional answer-generation logic used by the main application.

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

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
.venv/bin/streamlit run app.py
```
