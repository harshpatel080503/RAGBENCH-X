"""
RAGBench-X: Shared Agentic Tools
Standardized tools for Track B multi-step agent research workflows (Prompt §11.2).
"""

from __future__ import annotations
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from benchmark.core.retrieval.retriever import SharedRetriever, RetrievalConfig


class ToolCallRecord(BaseModel):
    """Execution trace of a single tool invocation."""
    tool_name: str
    tool_input: Dict[str, Any]
    tool_output: Any
    latency_ms: float
    status: str = "success"


class SharedAgentTools:
    """Standardized tool library exposed to agentic frameworks."""

    def __init__(self, retriever: SharedRetriever):
        self.retriever = retriever

    def search_corpus(self, query: str, top_k: int = 3) -> Dict[str, Any]:
        """Tool: Searches vector store for relevant chunks."""
        context = self.retriever.retrieve(query=query, config=RetrievalConfig(top_k=top_k))
        return {
            "query": query,
            "chunks": [c.model_dump() for c in context.chunks],
            "retrieval_latency_ms": context.retrieval_latency_ms,
        }

    def get_document_chunks(self, document_id: str) -> Dict[str, Any]:
        """Tool: Retrieves all chunks associated with a specific document title."""
        doc_norm = document_id.lower().replace("_", " ").strip()
        matching = [
            c.model_dump() for c in self.retriever.vector_store.chunks
            if doc_norm == c.document_id.lower().replace("_", " ").strip()
            or doc_norm in c.title.lower()
        ]
        return {
            "document_id": document_id,
            "chunks_found": len(matching),
            "chunks": matching,
        }

    def verify_citation(self, claim: str, chunk_id: str) -> Dict[str, Any]:
        """Tool: Verifies whether a specific chunk text supports the given claim."""
        chunk = self.retriever.vector_store.chunk_map.get(chunk_id)
        if not chunk:
            return {"supported": False, "reason": "Chunk not found in corpus"}

        # Word overlap verification
        claim_words = set(claim.lower().split())
        chunk_words = set(chunk.text.lower().split())
        overlap = len(claim_words.intersection(chunk_words))
        ratio = overlap / max(1, len(claim_words))

        return {
            "chunk_id": chunk_id,
            "document_id": chunk.document_id,
            "overlap_ratio": round(ratio, 3),
            "supported": ratio >= 0.40,
        }
