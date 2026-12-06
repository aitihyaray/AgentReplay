"""Offline CrewAI example smoke test."""

from __future__ import annotations

import pytest

import agentreplay


pytest.importorskip("crewai")


def test_offline_crewai_example_records_tool():
    from examples import crewai_offline

    crewai_offline.FakeProvider.calls = 0
    result = crewai_offline.main()

    assert result == "CrewAI completed this task with the offline fake provider."
    assert crewai_offline.FakeProvider.calls == 1

    tool_spans = [
        span for span in agentreplay.get_recorded_spans()
        if span.type == "tool" and span.name == "lookup_status"
    ]
    assert len(tool_spans) == 1
    assert tool_spans[0].input == {"args": [], "kwargs": {"item": "A1"}}
    assert tool_spans[0].output == "A1: ready"
    assert tool_spans[0].error is None
