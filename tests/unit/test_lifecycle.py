"""
Unit tests for Run Lifecycle State Machine.
Verifies legal and illegal transitions according to Invariant Invariants.
"""

import pytest
from benchmark.controller.lifecycle.state import LifecycleManager, RunState


def test_legal_lifecycle_transitions():
    lm = LifecycleManager(run_id="run_lc_001")
    assert lm.current_state == RunState.CREATED
    assert lm.is_terminal() is False

    lm.transition_to(RunState.VALIDATED, reason="Config valid")
    assert lm.current_state == RunState.VALIDATED

    lm.transition_to(RunState.QUEUED, reason="Enqueued")
    assert lm.current_state == RunState.QUEUED

    lm.transition_to(RunState.PREPARING, reason="Building index")
    assert lm.current_state == RunState.PREPARING

    lm.transition_to(RunState.WARMING_UP, reason="Warmup requests")
    assert lm.current_state == RunState.WARMING_UP

    lm.transition_to(RunState.RUNNING, reason="Active window")
    assert lm.current_state == RunState.RUNNING

    lm.transition_to(RunState.EVALUATING, reason="Computing metrics")
    assert lm.current_state == RunState.EVALUATING

    lm.transition_to(RunState.COMPLETED, reason="Done")
    assert lm.current_state == RunState.COMPLETED
    assert lm.is_terminal() is True
    assert len(lm.history) == 8


def test_illegal_lifecycle_transitions():
    lm = LifecycleManager(run_id="run_lc_002")

    # Direct jump from CREATED to COMPLETED is forbidden
    with pytest.raises(ValueError) as exc:
        lm.transition_to(RunState.COMPLETED)
    assert "Illegal state transition" in str(exc.value)

    # Transitioning from COMPLETED to anything else is forbidden
    lm.transition_to(RunState.VALIDATED)
    lm.transition_to(RunState.FAILED, reason="Fatal error")
    assert lm.is_terminal() is True

    with pytest.raises(ValueError):
        lm.transition_to(RunState.RUNNING)
