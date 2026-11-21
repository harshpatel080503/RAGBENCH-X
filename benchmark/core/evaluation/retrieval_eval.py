"""
RAGBench-X: Retrieval Quality Evaluation Engine
Computes Recall@K, Precision@K, MRR, nDCG@K, and Gold Evidence Coverage.
"""

from __future__ import annotations
from typing import Dict, List, Set
import math
from pydantic import BaseModel


class RetrievalMetrics(BaseModel):
    """Evaluated retrieval performance metrics."""
    recall_at_k: float
    precision_at_k: float
    reciprocal_rank: float
    ndcg_at_k: float
    gold_chunk_coverage: float
    retrieved_count: int
    gold_count: int


class RetrievalEvaluator:
    """Calculates information retrieval quality against ground-truth supporting facts."""

    @classmethod
    def evaluate(
        cls,
        retrieved_chunk_ids: List[str],
        gold_chunk_ids: List[str],
        gold_doc_titles: List[str] = None,
        retrieved_doc_titles: List[str] = None,
        k: int = 3,
    ) -> RetrievalMetrics:
        """
        Computes IR metrics comparing retrieved items against gold references.
        Supports both chunk-level and document-title level matching.
        """
        top_retrieved = retrieved_chunk_ids[:k]
        gold_set = set(gold_chunk_ids)

        # Fallback to document title matching if titles are provided
        if not gold_set and gold_doc_titles and retrieved_doc_titles:
            gold_set = set([t.lower().strip() for t in gold_doc_titles])
            top_retrieved = [t.lower().strip() for t in retrieved_doc_titles[:k]]

        retrieved_set = set(top_retrieved)
        hits = retrieved_set.intersection(gold_set)

        # Recall@K
        recall = len(hits) / max(1, len(gold_set)) if gold_set else 1.0

        # Precision@K
        precision = len(hits) / max(1, len(top_retrieved)) if top_retrieved else 0.0

        # Reciprocal Rank (MRR element)
        rr = 0.0
        for rank, item in enumerate(top_retrieved, start=1):
            if item in gold_set:
                rr = 1.0 / rank
                break

        # nDCG@K (Binary relevance)
        dcg = 0.0
        for rank, item in enumerate(top_retrieved, start=1):
            if item in gold_set:
                dcg += 1.0 / math.log2(rank + 1)

        # Ideal DCG
        idcg = sum(1.0 / math.log2(r + 1) for r in range(1, min(len(gold_set), k) + 1))
        ndcg = (dcg / idcg) if idcg > 0.0 else 0.0

        # Gold Coverage
        coverage = 1.0 if hits else 0.0

        return RetrievalMetrics(
            recall_at_k=round(recall, 4),
            precision_at_k=round(precision, 4),
            reciprocal_rank=round(rr, 4),
            ndcg_at_k=round(ndcg, 4),
            gold_chunk_coverage=round(coverage, 4),
            retrieved_count=len(top_retrieved),
            gold_count=len(gold_set),
        )
