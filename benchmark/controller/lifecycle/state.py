"""
RAGBench-X: Run Lifecycle State Machine
Tracks and enforces deterministic transitions for benchmark runs (Prompt §13.2).
"""

from __future__ import annotations
from enum import Enum
from typing import Dict, List, Optional
import time
from pydantic import BaseModel, Field


class RunState(str, Enum):
    CREATED = "CREATED"
    VALIDATED = "VALIDATED"
    QUEUED = "QUEUED"
    PREPARING = "PREPARING"
    WARMING_UP = "WARMING_UP"
    RUNNING = "RUNNING"
    EVALUATING = "EVALUATING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"
    PARTIAL = "PARTIAL"
    BLOCKED = "BLOCKED"


class StateTransition(BaseModel):
    from_state: RunState
    to_state: RunState
    timestamp: float = Field(default_factory=time.time)
    reason: Optional[str] = None


class LifecycleManager:
    """Manages legal state machine transitions and execution timestamps."""

    VALID_TRANSITIONS: Dict[RunState, List[RunState]] = {
        RunState.CREATED: [RunState.VALIDATED, RunState.FAILED],
        RunState.VALIDATED: [RunState.QUEUED, RunState.BLOCKED, RunState.FAILED],
        RunState.QUEUED: [RunState.PREPARING, RunState.CANCELLED, RunState.FAILED],
        RunState.PREPARING: [RunState.WARMING_UP, RunState.RUNNING, RunState.CANCELLED, RunState.FAILED],
        RunState.WARMING_UP: [RunState.RUNNING, RunState.CANCELLED, RunState.FAILED],
        RunState.RUNNING: [RunState.EVALUATING, RunState.PARTIAL, RunState.CANCELLED, RunState.FAILED],
        RunState.EVALUATING: [RunState.COMPLETED, RunState.FAILED],
        RunState.COMPLETED: [],
        RunState.FAILED: [],
        RunState.CANCELLED: [],
        RunState.PARTIAL: [RunState.EVALUATING, RunState.COMPLETED],
        RunState.BLOCKED: [RunState.QUEUED, RunState.CANCELLED],
    }

    def __init__(self, run_id: str, initial_state: RunState = RunState.CREATED):
        self.run_id = run_id
        self.current_state = initial_state
        self.history: List[StateTransition] = [
            StateTransition(from_state=initial_state, to_state=initial_state, reason="Initialization")
        ]

    def transition_to(self, new_state: RunState, reason: Optional[str] = None) -> bool:
        """Transitions to a new state if legally permitted."""
        allowed = self.VALID_TRANSITIONS.get(self.current_state, [])
        if new_state not in allowed:
            raise ValueError(
                f"Illegal state transition from {self.current_state} to {new_state} for run {self.run_id}."
            )

        transition = StateTransition(
            from_state=self.current_state,
            to_state=new_state,
            timestamp=time.time(),
            reason=reason,
        )
        self.history.append(transition)
        self.current_state = new_state
        return True

    def is_terminal(self) -> bool:
        return self.current_state in [RunState.COMPLETED, RunState.FAILED, RunState.CANCELLED]
