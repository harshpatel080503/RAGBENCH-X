"""
RAGBench-X: Persistent Vector Store & Index Builder
Manages embeddings, FAISS vector index creation, persistence, and SHA-256 verification.
"""

from __future__ import annotations
import json
import hashlib
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import numpy as np

from benchmark.core.retrieval.chunker import TextChunk


class VectorStore:
    """FAISS-based vector index manager with cosine similarity and deterministic fallback."""

    def __init__(self, index_name: str = "pilot_faiss", model_name: str = "deterministic_hash"):
        self.index_name = index_name
        self.model_name = model_name
        self.chunks: List[TextChunk] = []
        self.chunk_map: Dict[str, TextChunk] = {}
        self.embeddings: Optional[np.ndarray] = None
        self._faiss_index = None
        self._embedder = None
        self._embedding_dim = 384

    def _get_embedder(self):
        """Lazy loader for SentenceTransformer with deterministic fallback."""
        if self._embedder is None:
            if self.model_name == "deterministic_hash" or os.environ.get("RAGBENCH_FAST_EMBED") == "1":
                self._embedder = "DETERMINISTIC_FALLBACK"
                self._embedding_dim = 384
            else:
                try:
                    from sentence_transformers import SentenceTransformer
                    self._embedder = SentenceTransformer(self.model_name)
                    self._embedding_dim = self._embedder.get_sentence_embedding_dimension()
                except Exception:
                    self._embedder = "DETERMINISTIC_FALLBACK"
                    self._embedding_dim = 384
        return self._embedder

    def embed_texts(self, texts: List[str]) -> np.ndarray:
        """Generates L2-normalized dense embeddings for a batch of texts."""
        embedder = self._get_embedder()
        if embedder != "DETERMINISTIC_FALLBACK":
            embeddings = embedder.encode(texts, normalize_embeddings=True, show_progress_bar=False)
            return np.array(embeddings, dtype=np.float32)
        else:
            # Deterministic, order-sensitive hash token embedding (sub-millisecond, offline)
            embs = []
            for t in texts:
                v = np.zeros(self._embedding_dim, dtype=np.float32)
                words = t.lower().replace(",", "").replace(".", "").replace("(", "").replace(")", "").split()
                for i, w in enumerate(words):
                    h = int(hashlib.md5(w.encode("utf-8")).hexdigest(), 16)
                    idx = h % self._embedding_dim
                    # Weight by position and frequency
                    v[idx] += 1.0 + (1.0 / (i + 1))
                norm = np.linalg.norm(v)
                if norm > 0:
                    v = v / norm
                embs.append(v)
            return np.array(embs, dtype=np.float32)

    def build_index(self, chunks: List[TextChunk]) -> str:
        """Builds FAISS index over text chunks and returns index SHA-256 checksum."""
        self.chunks = chunks
        self.chunk_map = {c.chunk_id: c for c in chunks}
        texts = [c.text for c in chunks]

        self.embeddings = self.embed_texts(texts)

        try:
            import faiss
            dim = self.embeddings.shape[1]
            index = faiss.IndexFlatIP(dim)  # Inner product on normalized vectors = Cosine similarity
            index.add(self.embeddings)
            self._faiss_index = index
        except Exception:
            self._faiss_index = None  # Numpy fallback

        return self.compute_index_hash()

    def search(self, query: str, top_k: int = 3) -> List[Tuple[TextChunk, float]]:
        """Searches top-k most similar chunks for a query string."""
        if not self.chunks or self.embeddings is None:
            return []

        query_emb = self.embed_texts([query])

        if self._faiss_index is not None:
            scores, indices = self._faiss_index.search(query_emb, min(top_k, len(self.chunks)))
            results = []
            for score, idx in zip(scores[0], indices[0]):
                if idx < len(self.chunks) and idx >= 0:
                    results.append((self.chunks[idx], float(score)))
            return results
        else:
            # Numpy cosine similarity fallback
            sims = np.dot(self.embeddings, query_emb.T).flatten()
            top_indices = np.argsort(-sims)[:top_k]
            return [(self.chunks[idx], float(sims[idx])) for idx in top_indices]

    def compute_index_hash(self) -> str:
        """Computes deterministic SHA-256 checksum of the vector representations."""
        if self.embeddings is None:
            return "empty_index"
        bytes_data = self.embeddings.tobytes()
        return hashlib.sha256(bytes_data).hexdigest()

    def save(self, index_dir: str | Path = "data/indexes") -> Path:
        """Persists the index vectors and metadata."""
        path = Path(index_dir) / self.index_name
        path.mkdir(parents=True, exist_ok=True)

        meta_file = path / "chunks_metadata.json"
        with open(meta_file, "w", encoding="utf-8") as f:
            json.dump([c.model_dump() for c in self.chunks], f, indent=2)

        emb_file = path / "embeddings.npy"
        np.save(str(emb_file), self.embeddings)

        hash_file = path / "index.sha256"
        with open(hash_file, "w", encoding="utf-8") as f:
            f.write(self.compute_index_hash())

        return path

    @classmethod
    def load(cls, index_dir: str | Path = "data/indexes", index_name: str = "pilot_faiss") -> VectorStore:
        """Loads a persisted vector index from disk."""
        path = Path(index_dir) / index_name
        store = cls(index_name=index_name)

        meta_file = path / "chunks_metadata.json"
        emb_file = path / "embeddings.npy"

        with open(meta_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        store.chunks = [TextChunk(**d) for d in data]
        store.chunk_map = {c.chunk_id: c for c in store.chunks}

        store.embeddings = np.load(str(emb_file))

        try:
            import faiss
            dim = store.embeddings.shape[1]
            index = faiss.IndexFlatIP(dim)
            index.add(store.embeddings)
            store._faiss_index = index
        except Exception:
            store._faiss_index = None

        return store
