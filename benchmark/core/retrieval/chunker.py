"""
RAGBench-X: Document Chunker & Corpus Hasher
Performs deterministic document chunking and computes cryptographic corpus hashes.
"""

from __future__ import annotations
import hashlib
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class TextChunk(BaseModel):
    """Normalized text chunk with stable identifier and metadata."""
    chunk_id: str
    document_id: str
    title: str
    text: str
    chunk_index: int
    token_count: int
    char_length: int
    sha256: str


class DocumentChunker:
    """Deterministic document chunking engine."""

    def __init__(self, target_chunk_size: int = 100, chunk_overlap: int = 20):
        self.target_chunk_size = target_chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk_documents(self, documents: List[Dict[str, Any]]) -> List[TextChunk]:
        """
        Splits a collection of documents into overlapping text chunks with deterministic IDs.
        """
        all_chunks: List[TextChunk] = []

        for doc in documents:
            title = doc.get("title", "untitled")
            doc_id = doc.get("doc_id", title.replace(" ", "_").lower())
            text = doc.get("text", "")

            # Word-based sliding window
            words = text.split()
            if not words:
                continue

            if len(words) <= self.target_chunk_size:
                # Document fits within a single chunk
                chunk_text = text
                chunk_id = f"{doc_id}#0"
                chunk_hash = hashlib.sha256(chunk_text.encode("utf-8")).hexdigest()
                all_chunks.append(
                    TextChunk(
                        chunk_id=chunk_id,
                        document_id=doc_id,
                        title=title,
                        text=chunk_text,
                        chunk_index=0,
                        token_count=len(words),
                        char_length=len(chunk_text),
                        sha256=chunk_hash,
                    )
                )
            else:
                start = 0
                idx = 0
                step = self.target_chunk_size - self.chunk_overlap
                while start < len(words):
                    end = min(start + self.target_chunk_size, len(words))
                    chunk_words = words[start:end]
                    chunk_text = " ".join(chunk_words)
                    chunk_id = f"{doc_id}#{idx}"
                    chunk_hash = hashlib.sha256(chunk_text.encode("utf-8")).hexdigest()

                    all_chunks.append(
                        TextChunk(
                            chunk_id=chunk_id,
                            document_id=doc_id,
                            title=title,
                            text=chunk_text,
                            chunk_index=idx,
                            token_count=len(chunk_words),
                            char_length=len(chunk_text),
                            sha256=chunk_hash,
                        )
                    )
                    idx += 1
                    if end == len(words):
                        break
                    start += step

        return all_chunks

    @staticmethod
    def compute_corpus_hash(chunks: List[TextChunk]) -> str:
        """Computes a deterministic SHA-256 checksum across all chunk hashes."""
        sorted_hashes = sorted([c.sha256 for c in chunks])
        combined = ":".join(sorted_hashes)
        return hashlib.sha256(combined.encode("utf-8")).hexdigest()
