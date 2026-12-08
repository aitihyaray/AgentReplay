"""Minimal LangChain example that runs without a provider account or network.

Usage (from the repository root)::

    pip install -e ".[langchain]"
    python examples/langchain_offline.py

The fake chat model stands in for a real LangChain ``BaseChatModel``. The
LangChain tool is still routed through AgentReplay's existing adapter.
"""

from __future__ import annotations

from typing import Any, ClassVar, Optional

import agentreplay
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.tools import tool


class FakeProvider(BaseChatModel):
    """Return a fixed answer so the example never makes a network request."""

    calls: ClassVar[int] = 0

    @property
    def _llm_type(self) -> str:
        return "fake-offline"

    def _generate(
        self,
        messages: list[BaseMessage],
        stop: Optional[list[str]] = None,
        run_manager: Optional[Any] = None,
        **kwargs: Any,
    ) -> ChatResult:
        type(self).calls += 1
        return ChatResult(
            generations=[
                ChatGeneration(
                    message=AIMessage(
                        content="LangChain completed this task with the offline fake provider."
                    )
                )
            ]
        )


@tool("lookup_status")
def lookup_status(item: str) -> str:
    """Return a canned status for the example item."""
    return f"{item}: ready"


def main(*, shutdown: bool = True) -> str:
    """Run one LangChain call and print the recorded tool spans."""
    agentreplay.init(
        api_key="ar_demo",
        endpoint="http://127.0.0.1:9",
        framework="langchain",
        flush_interval=3600,
    )

    status = lookup_status.invoke({"item": "A1"})
    result = FakeProvider().invoke(f"Report this status: {status}.")
    print(result.content)
    print("spans:", [(span.type, span.name) for span in agentreplay.get_recorded_spans()])
    if shutdown:
        agentreplay.shutdown()
    return str(result.content)


if __name__ == "__main__":
    main()
