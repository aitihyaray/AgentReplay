"""Smoke test for the offline CrewAI example."""

from __future__ import annotations

import pytest

import agentreplay


pytest.importorskip("crewai")


def test_offline_crewai_example_uses_fake_provider():
    from examples import crewai_offline

    result = crewai_offline.main()

    assert result == "CrewAI completed this task with the offline fake provider."
    assert any(
        span.type == "tool" and span.name == "lookup_status"
        for span in agentreplay.get_recorded_spans()
    )
