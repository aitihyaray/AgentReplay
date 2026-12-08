"""Offline LangChain example smoke test."""

from __future__ import annotations

import pytest

import agentreplay


pytest.importorskip("langchain_core")


def test_offline_langchain_example_records_tool():
    from examples import langchain_offline

    langchain_offline.FakeProvider.calls = 0
    try:
        result = langchain_offline.main(shutdown=False)

        assert result == "LangChain completed this task with the offline fake provider."
        assert langchain_offline.FakeProvider.calls == 1

        tool_spans = [
            span
            for span in agentreplay.get_recorded_spans()
            if span.type == "tool" and span.name == "lookup_status"
        ]
        assert len(tool_spans) == 1
        assert tool_spans[0].input == {"args": [{"item": "A1"}], "kwargs": {}}
        assert tool_spans[0].output == "A1: ready"
        assert tool_spans[0].error is None
    finally:
        agentreplay.shutdown()
