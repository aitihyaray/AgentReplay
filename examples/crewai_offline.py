"""Minimal CrewAI example that runs without a provider account or network.

Usage (from the repository root)::

    pip install -e ".[crewai]"
    python examples/crewai_offline.py

The fake provider stands in for a real CrewAI ``BaseLLM`` implementation. The
CrewAI tool is still routed through AgentReplay's existing CrewAI adapter.
"""

from __future__ import annotations

from typing import Any, Optional

import agentreplay
from crewai import Agent, Crew, Process, Task
from crewai.llms.base_llm import BaseLLM
from crewai.tools import tool


class FakeProvider(BaseLLM):
    """Return a fixed answer so the example never makes a network request."""

    def __init__(self) -> None:
        super().__init__(model="fake/offline")

    def call(
        self,
        messages: str | list[dict[str, Any]],
        callbacks: Optional[list[Any]] = None,
        available_functions: Optional[dict[str, Any]] = None,
        **kwargs: Any,
    ) -> str:
        return "CrewAI completed this task with the offline fake provider."


@tool("lookup_status")
def lookup_status(item: str) -> str:
    """Return a canned status for the example item."""
    return f"{item}: ready"


def main() -> str:
    """Run one CrewAI task and print the recorded tool spans."""
    agentreplay.init(
        api_key="ar_demo",
        endpoint="http://127.0.0.1:9",
        framework="crewai",
        flush_interval=3600,
    )

    agent = Agent(
        role="Offline assistant",
        goal="Complete a small task without making network requests",
        backstory="A deterministic assistant used in an example and test.",
        llm=FakeProvider(),
        tools=[lookup_status],
        verbose=False,
    )
    status = lookup_status.run(item="A1")
    task = Task(
        description=f"Report this status: {status}.",
        expected_output="A short status report.",
        agent=agent,
    )

    result = Crew(agents=[agent], tasks=[task], process=Process.sequential).kickoff()
    print(result.raw)
    print("spans:", [(span.type, span.name) for span in agentreplay.get_recorded_spans()])
    agentreplay.shutdown()
    return result.raw


if __name__ == "__main__":
    main()
