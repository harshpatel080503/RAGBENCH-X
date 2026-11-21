"""
Unit tests for Phase 2: Shared Retrieval and Evaluation Engine.
Verifies chunking, vector indexing, retrieval budget enforcement, and IR metrics.
"""

import pytest
from pathlib import Path
from benchmark.workloads.datasets.hotpot_loader import HotpotQALoader
from benchmark.core.retrieval.chunker import DocumentChunker
from benchmark.core.retrieval.vector_store import VectorStore
from benchmark.core.retrieval.retriever import SharedRetriever, RetrievalConfig
from benchmark.core.evaluation.retrieval_eval import RetrievalEvaluator


def test_hotpot_loader_and_corpus_creation(tmp_path: Path):
    questions = HotpotQALoader.load_or_create_pilot(output_dir=tmp_path)
    assert len(questions) >= 8
    assert questions[0].question_id == "hotpot_001"
    assert "Scott Derrickson" in questions[0].gold_supporting_titles

    corpus_docs = HotpotQALoader.create_corpus_documents(questions, output_dir=tmp_path)
    assert len(corpus_docs) >= 15
    titles = [d["title"] for d in corpus_docs]
    assert "Arthur Ashe Stadium" in titles
    assert "Steve Jobs" in titles


def test_document_chunker_and_corpus_hash():
    docs = [
        {"title": "Doc A", "text": "This is a short test document for chunking."},
        {"title": "Doc B", "text": "Word " * 150},  # 150 words -> should split with chunk_size=100
    ]
    chunker = DocumentChunker(target_chunk_size=100, chunk_overlap=20)
    chunks = chunker.chunk_documents(docs)
    assert len(chunks) >= 3
    assert chunks[0].chunk_id.startswith("doc_a")
    assert chunks[0].sha256 is not None

    corpus_hash = DocumentChunker.compute_corpus_hash(chunks)
    assert isinstance(corpus_hash, str)
    assert len(corpus_hash) == 64


def test_vector_store_indexing_and_search(tmp_path: Path):
    docs = [
        {"title": "Tennis", "text": "Arthur Ashe Stadium is a major tennis venue located in Queens, New York."},
        {"title": "Cinema", "text": "Christopher Nolan directed Inception, a movie starring Leonardo DiCaprio."},
        {"title": "Computers", "text": "Steve Wozniak co-founded Apple Computer with Steve Jobs in California."},
    ]
    chunker = DocumentChunker(target_chunk_size=50, chunk_overlap=10)
    chunks = chunker.chunk_documents(docs)

    store = VectorStore(index_name="test_index")
    index_hash = store.build_index(chunks)
    assert len(index_hash) == 64

    # Search for tennis
    results = store.search("Where is the tennis stadium located?", top_k=2)
    assert len(results) == 2
    top_chunk, score = results[0]
    assert "Arthur Ashe" in top_chunk.text
    assert score > 0.0

    # Persistence and reload test
    saved_path = store.save(index_dir=tmp_path)
    assert (saved_path / "chunks_metadata.json").exists()
    assert (saved_path / "embeddings.npy").exists()

    loaded_store = VectorStore.load(index_dir=tmp_path, index_name="test_index")
    assert len(loaded_store.chunks) == len(store.chunks)
    loaded_results = loaded_store.search("tennis", top_k=1)
    assert "Arthur Ashe" in loaded_results[0][0].text


def test_shared_retriever_budget_enforcement():
    docs = [
        {"title": "Doc 1", "text": "One two three four five six seven eight nine ten."},
        {"title": "Doc 2", "text": "Eleven twelve thirteen fourteen fifteen sixteen seventeen."},
        {"title": "Doc 3", "text": "Eighteen nineteen twenty twenty-one twenty-two twenty-three."},
    ]
    chunker = DocumentChunker(target_chunk_size=50)
    chunks = chunker.chunk_documents(docs)
    store = VectorStore(index_name="budget_index")
    store.build_index(chunks)

    retriever = SharedRetriever(store)

    # Context budget of 15 tokens: Doc 3 (6 tokens) + Doc 2 (7 tokens) = 13 <= 15. Doc 1 (10 tokens) causes truncation.
    cfg = RetrievalConfig(top_k=3, context_budget_tokens=15)
    retrieved = retriever.retrieve("count numbers", config=cfg)

    assert len(retrieved.chunks) == 2
    assert retrieved.truncated_due_to_budget is True
    assert retrieved.total_tokens <= 15
    assert retrieved.retrieval_latency_ms >= 0.0


def test_retrieval_evaluator_metrics():
    # Scenario: Retrieved 3 items [A, B, C]. Gold is [B, D].
    # Hits = {B} (1 hit)
    # Recall@3 = 1 / 2 = 0.5
    # Precision@3 = 1 / 3 = 0.3333
    # First hit is at rank 2 -> RR = 1 / 2 = 0.5
    retrieved = ["A", "B", "C"]
    gold = ["B", "D"]

    metrics = RetrievalEvaluator.evaluate(
        retrieved_chunk_ids=retrieved,
        gold_chunk_ids=gold,
        k=3,
    )
    assert metrics.recall_at_k == 0.5
    assert abs(metrics.precision_at_k - 0.3333) < 0.001
    assert metrics.reciprocal_rank == 0.5
    assert metrics.gold_chunk_coverage == 1.0
    assert metrics.ndcg_at_k > 0.0
