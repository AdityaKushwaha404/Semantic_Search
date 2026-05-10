"""Simple evaluation: ingest demo docs and compare semantic vs keyword results.

Usage: from repo root:
  source .venv/bin/activate
  python scripts/evaluate_search.py
"""
import os
from rag.ingest import ingest_text
from rag.retrieve import search


def load_demo(path):
    with open(path, 'r') as f:
        return f.read()


def main():
    base = os.path.join(os.getcwd(), 'demo_docs')
    files = ['doc_A.txt', 'doc_B.txt']
    for fn in files:
        txt = load_demo(os.path.join(base, fn))
        ingest_text(txt, source=fn)

    queries = [
        ('who is the candidate', 'Alice'),
        ('who is the applicant', 'Bob'),
    ]

    for q, expected in queries:
        sem = search(q, mode='Semantic', top_k=3)
        key = search(q, mode='Keyword', top_k=3)
        print('Query:', q)
        print(' Semantic top docs:')
        print(sem.get('documents', [[]])[0])
        print(' Similarities:', sem.get('similarities', [[]])[0])
        print(' Keyword top docs:')
        print(key.get('documents', [[]])[0])
        print('---')


if __name__ == '__main__':
    main()
