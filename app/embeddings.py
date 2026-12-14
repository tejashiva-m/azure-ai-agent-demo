"""Demo embeddings — hash-based, no API key, no external model.

This is a *demo-only* stand-in for a real embedding model (e.g. a
sentence-transformer or a managed embedding API). It maps text to a fixed
deterministic vector so the RAG retrieval flow — embed -> store -> cosine
search -> rank — can be exercised end to end without any credentials.

DIM is 512, not 64: at 64 dimensions, hash collisions made unrelated
passages rank too highly (lesson learned in the sibling genai-rag-fastapi
demo). 512 keeps the demo retrieval signal usable.

Do NOT present this as a production embedding model.
"""
import hashlib
import math

DIM = 512

# Common words carry no retrieval signal and, in a tiny demo corpus, let
# unrelated passages outrank relevant ones. Filtered out before hashing.
STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does",
    "for", "from", "how", "i", "in", "is", "it", "me", "my", "of", "on",
    "or", "the", "to", "what", "when", "where", "who", "with", "you",
    "your", "is", "am", "was", "were", "this", "that", "there", "here",
}


def _normalize(word: str) -> str:
    """Lowercase, strip punctuation, light plural stemming ('passwords'->'password')."""
    word = "".join(ch for ch in word.lower() if ch.isalnum() or ch in "-_")
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        word = word[:-1]
    return word


def embed(text: str, dim: int = DIM) -> list[float]:
    """Deterministic pseudo-embedding: hash words into `dim` buckets."""
    vec = [0.0] * dim
    for raw in text.lower().split():
        word = _normalize(raw)
        if not word or word in STOPWORDS:
            continue
        h = int(hashlib.sha256(word.encode()).hexdigest(), 16)
        vec[h % dim] += 1.0
    norm = math.sqrt(sum(x * x for x in vec)) or 1.0
    return [x / norm for x in vec]


def cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a)) or 1.0
    nb = math.sqrt(sum(x * x for x in b)) or 1.0
    return dot / (na * nb)
