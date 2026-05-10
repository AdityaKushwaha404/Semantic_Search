import streamlit as st
from config import USE_LLM
from rag.ingest import ingest_pdf, collection
from rag.retrieve import search
from rag.pdf_loader import load_pdf
import re

st.set_page_config(page_title="PDF Semantic Search", layout="wide")
st.title("PDF Semantic Search (Offline)")

uploaded_file = st.file_uploader("Upload PDF", type="pdf")

if uploaded_file:
    with open("temp.pdf", "wb") as f:
        f.write(uploaded_file.read())

    try:
        ingest_pdf("temp.pdf")
        st.success("PDF processed and indexed!")
    except Exception as e:
        st.error(f"Failed to process PDF: {e}")
        st.stop()

mode = st.radio("Search Mode", ["Semantic", "Keyword"])

query = st.text_input("Enter your query")

if query:
    try:
        results = search(query, mode=mode, top_k=3)
    except Exception as e:
        st.error(f"Search failed: {e}")
        results = {"documents": [[]], "distances": [[]]}

    st.subheader("Top Results")
    docs = results.get("documents", [[]])[0]
    distances = results.get("distances", [[]])[0]

    for i in range(len(docs)):
        doc = docs[i]
        distance = distances[i] if i < len(distances) else None
        # Prefer normalized similarity if available
        sim = None
        if results.get("similarities"):
            sims = results.get("similarities", [[]])[0]
            sim = sims[i] if i < len(sims) else None

        # Format and highlight query terms in the document snippet
        def highlight(text, terms):
            try:
                for t in terms:
                    if not t.strip():
                        continue
                    text = re.sub(re.escape(t), f"**{t}**", text, flags=re.IGNORECASE)
            except Exception:
                pass
            return text

        snippet = doc if len(doc) < 1000 else doc[:1000] + "..."
        snippet = highlight(snippet, query.split())
        st.write(f"{i+1}. {snippet}")
        if sim is not None:
            st.write(f"Similarity Score: {sim:.2f} (0.00–1.00)")
        elif distance is not None:
            similarity = 1 - distance
            st.write(f"Similarity Score (approx): {similarity:.2f}")
        st.write("---")

    # Optional LLM answer (disabled by default)
    if USE_LLM:
        from main import answer_query

        with st.spinner("Generating answer with LLM..."):
            answer = answer_query(query)
        st.subheader("Answer")
        st.write(answer)
