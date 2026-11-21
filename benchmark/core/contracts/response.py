"""
RAGBench-X: Standard Response Contracts
Defines BenchmarkResponse, ResponseStatus, StageTimings, Citation, and related schemas.
"""

from __future__ import annotations
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
import uuid


class ResponseStatus(str, Enum):
    SUCCESS = "success"
    TIMEOUT = "timeout"
    OOM = "out_of_memory"
    ERROR = "error"
    PARTIAL = "partial"
    REJECTED = "rejected"


class Citation(BaseModel):
    """Citation reference supporting generated answer claims."""
    citation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    document_id: str
    chunk_id: str
    quote_text: Optional[str] = None
    character_start: Optional[int] = None
    character_end: Optional[int] = None


class StageTimings(BaseModel):
    """Microsecond-precision monotonic stage timing breakdown."""
    orchestration_in_ms: float = 0.0
    embed_ms: float = 0.0
    retrieve_ms: float = 0.0
    rerank_ms: float = 0.0
    prompt_build_ms: float = 0.0
    queue_ms: float = 0.0
    ttft_ms: float = 0.0
    decode_ms: float = 0.0
    orchestration_out_ms: float = 0.0


class BenchmarkResponse(BaseModel):
    """
    Authoritative response contract emitted by all framework adapters.
    Guarantees Invariant D (Audit Traceability) and Invariant G (Failure Visibility).
    """
    request_id: str
    run_id: str
    framework: str
    model: str
    generated_answer: str = ""
    normalized_answer: str = ""
    
    # Grounding and retrieval outputs
    citations: List[Citation] = Field(default_factory=list)
    cited_chunk_ids: List[str] = Field(default_factory=list)
    retrieved_chunk_ids: List[str] = Field(default_factory=list)
    retrieval_scores: List[float] = Field(default_factory=list)
    
    # Execution status and error handling
    response_status: ResponseStatus = ResponseStatus.SUCCESS
    error_type: Optional[str] = None
    error_message: Optional[str] = None
    retry_count: int = 0
    timeout_flag: bool = False
    
    # Token and call accounting
    input_token_count: int = 0
    output_token_count: int = 0
    number_of_llm_calls: int = 1
    number_of_retrieval_calls: int = 1
    number_of_tool_calls: int = 0
    number_of_agent_steps: int = 0

    # Timing metrics
    start_timestamp_ns: int = 0
    end_timestamp_ns: int = 0
    end_to_end_latency_ms: float = 0.0
    stage_timings: StageTimings = Field(default_factory=StageTimings)

    # Tracing & artifacts
    trace_id: str
    artifact_references: Dict[str, str] = Field(default_factory=dict)
