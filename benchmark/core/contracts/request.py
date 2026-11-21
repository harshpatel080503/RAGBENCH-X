"""
RAGBench-X: Standard Request Contracts
Defines BenchmarkRequest, TaskType, RetrievalConfig, GenerationConfig, and related schemas.
"""

from __future__ import annotations
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, ConfigDict
import uuid


class TaskType(str, Enum):
    FACTUAL_QA = "factual_qa"
    MULTI_HOP_SYNTHESIS = "multi_hop_synthesis"
    REASONING = "reasoning"
    CITATION_VERIFICATION = "citation_verification"
    AGENTIC_RESEARCH = "agentic_research"
    CACHE_REPEATED = "cache_repeated"
    CACHE_SEMANTIC = "cache_semantic"


class RetrievalConfig(BaseModel):
    """Configuration for retrieval within a benchmark cell."""
    model_config = ConfigDict(frozen=True)

    top_k: int = Field(default=3, ge=1, le=100, description="Number of context chunks to retrieve")
    score_threshold: Optional[float] = Field(default=None, description="Similarity cutoff threshold")
    rerank_enabled: bool = Field(default=False, description="Whether cross-encoder reranking is enabled")
    reranker_model: Optional[str] = Field(default=None, description="Model identifier for reranking")
    context_budget_tokens: int = Field(default=2048, ge=1, le=128000, description="Max input context tokens")
    vector_index_name: str = Field(default="hotpot_pilot_faiss", description="Index identifier")


class GenerationConfig(BaseModel):
    """Configuration for LLM decoding, pinned for fairness."""
    model_config = ConfigDict(frozen=True)

    temperature: float = Field(default=0.0, ge=0.0, le=2.0, description="Sampling temperature")
    top_p: float = Field(default=1.0, ge=0.0, le=1.0, description="Nucleus sampling probability")
    max_output_tokens: int = Field(default=512, ge=1, le=8192, description="Max completion tokens")
    stop_sequences: List[str] = Field(default_factory=lambda: ["\n\nQuestion:", "<|endoftext|>"], description="Stop tokens")
    seed: int = Field(default=42, description="Random seed for deterministic generation")
    system_prompt_version: str = Field(default="v1_standard", description="System prompt template version")


class TraceContext(BaseModel):
    """Trace correlation identifiers."""
    trace_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    parent_span_id: Optional[str] = None
    sampled: bool = True


class ReplayChunk(BaseModel):
    """Pre-retrieved chunk used during Fixed-Evidence Replay Mode."""
    chunk_id: str
    document_id: str
    text: str
    retrieval_score: float = 1.0
    rank: int = 1


class EvaluatorMetadata(BaseModel):
    """
    Gold reference metadata separated from adapter visibility.
    Adapters must NOT access this during generation.
    """
    model_config = ConfigDict(frozen=True)

    reference_answers: List[str] = Field(default_factory=list)
    gold_supporting_chunk_ids: List[str] = Field(default_factory=list)
    gold_supporting_doc_ids: List[str] = Field(default_factory=list)
    question_difficulty: Optional[str] = None
    question_category: Optional[str] = None


class BenchmarkRequest(BaseModel):
    """
    Authoritative request contract submitted to framework adapters.
    Guarantees Invariant A (Functional Comparability) and Invariant B (Shared Services).
    """
    request_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    run_id: str = Field(..., description="Unique run identifier")
    experiment_id: str = Field(..., description="Unique experiment identifier")
    question_id: str = Field(..., description="Unique dataset question ID")
    question_text: str = Field(..., min_length=1, description="Raw question prompt")
    task_type: TaskType = Field(default=TaskType.FACTUAL_QA)
    framework_name: str = Field(..., description="Adapter framework being benchmarked")
    model_identifier: str = Field(..., description="Model checkpoint or endpoint name")
    dataset_identifier: str = Field(default="hotpotqa_pilot", description="Dataset identifier")
    
    retrieval_configuration: RetrievalConfig = Field(default_factory=RetrievalConfig)
    generation_configuration: GenerationConfig = Field(default_factory=GenerationConfig)
    trace_context: TraceContext = Field(default_factory=TraceContext)

    # Replay mode: if populated, adapter skips retrieval and uses these chunks directly
    replay_chunks: Optional[List[ReplayChunk]] = None

    # Evaluator metadata: segregated from generator prompt construction
    evaluator_metadata: Optional[EvaluatorMetadata] = None

    custom_attributes: Dict[str, Any] = Field(default_factory=dict)
