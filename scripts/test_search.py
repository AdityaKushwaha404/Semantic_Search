"""Lightweight smoke tests for semantic vs keyword search.
Run with: `source .venv/bin/activate && python scripts/test_search.py`
"""
from rag.ingest import ingest_text
from rag.retrieve import search


def load_demo_text(path):
    with open(path, 'r') as f:
        return f.read()


def run_tests():
    base = 'demo_docs'
    ingest_text(load_demo_text(f'{base}/doc_A.txt'), source='doc_A')
    ingest_text(load_demo_text(f'{base}/doc_B.txt'), source='doc_B')

    q = 'who is the candidate'
    sem = search(q, mode='Semantic', top_k=2)
    key = search(q, mode='Keyword', top_k=2)

    sem_docs = sem.get('documents', [[]])[0]
    key_docs = key.get('documents', [[]])[0]

    print('Semantic top:', sem_docs)
    print('Keyword top:', key_docs)

    assert any('Alice' in d or 'Alice' in (m.get('source','') if isinstance(m,dict) else '') for d, m in zip(sem_docs, sem.get('metadatas',[[]])[0] if sem.get('metadatas') else [{}]*len(sem_docs))), 'Semantic search did not return Alice as expected'

    assert any('Alice' in d for d in key_docs) or any('doc_A' in (m.get('source','') if isinstance(m,dict) else '') for m in (key.get('metadatas',[[]])[0] if key.get('metadatas') else [])), 'Keyword search did not return doc_A as expected'

    print('Smoke tests passed')


if __name__ == '__main__':
    run_tests()
