"""In-memory vector store — demo only.

Stores (id, text, embedding) triples and returns the top-k most similar
documents by cosine similarity. This is the retrieval half of RAG at demo
scale; a production system would use a real vector database (e.g.
pgvector, OpenSearch, Azure AI Search) with persistence and indexing.
"""
from .embeddings import cosine_similarity, embed


class InMemoryVectorStore:
    def __init__(self):
        self._docs: list[dict] = []
        self._next_id = 1

    def add(self, text: str) -> dict:
        doc = {"id": self._next_id, "text": text, "embedding": embed(text)}
        self._next_id += 1
        self._docs.append(doc)
        return {"id": doc["id"], "text": doc["text"]}

    def search(self, query: str, top_k: int = 3) -> list[dict]:
        if not self._docs:
            return []
        q = embed(query)
        ranked = sorted(
            self._docs,
            key=lambda d: cosine_similarity(q, d["embedding"]),
            reverse=True,
        )
        return [
            {"id": d["id"], "text": d["text"],
             "score": round(cosine_similarity(q, d["embedding"]), 4)}
            for d in ranked[:top_k]
        ]

    def count(self) -> int:
        return len(self._docs)

    def clear(self) -> None:
        self._docs.clear()
        self._next_id = 1


# One shared store for the demo app lifetime.
store = InMemoryVectorStore()
