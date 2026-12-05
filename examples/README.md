# Examples

These examples show AgentReplay integrations. Offline examples use deterministic
fake providers and need no API keys or network access.

| Example | Integration | Run |
|---|---|---|
| [`byo_agent/demo.py`](byo_agent/demo.py) | Plain Anthropic agent with offline replay | `python -m examples.byo_agent.demo` |
| [`crewai_offline.py`](crewai_offline.py) | CrewAI with a fake `BaseLLM` provider | `python examples/crewai_offline.py` |
| [`langgraph_demo.py`](langgraph_demo.py) | LangGraph node and tool spans | `python examples/langgraph_demo.py` |
| [`resume_bot.py`](resume_bot.py) | OpenAI-compatible provider | `python examples/resume_bot.py` |

## Offline CrewAI example

Install the optional CrewAI dependency and run the example from the repository
root:

```bash
pip install -e ".[crewai]"
python examples/crewai_offline.py
```

Expected output:

```text
CrewAI completed this task with the offline fake provider.
spans: [('tool', 'lookup_status')]
```

The fake provider is called once, and `lookup_status` is recorded through the
CrewAI adapter.
