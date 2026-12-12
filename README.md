# Incident Agent Lab

A Python project that coordinates specialists to draft and review a response to
a backend incident. It includes sample Kafka consumer lag and API latency
runbooks, a scripted demo, and a live Ollama mode.

| Component | Responsibility |
| --- | --- |
| LangGraph supervisor | Owns routing and allows one revision before escalating |
| LangChain investigator | Calls a read-only runbook tool and summarizes evidence |
| Deep Agents planner | Drafts a plan and can delegate risk analysis to a safety subagent |
| LangChain reviewer | Returns structured approval and feedback |

```mermaid
flowchart TD
    I[Investigate] --> D[Draft]
    D --> R[Review]
    R --> S{Supervisor}
    S -->|Approved| A[Return plan]
    S -->|First rejection| D
    S -->|Second rejection| H[Flag for human review]
```

The graph runs the outer workers in sequence. Within the planner, Deep Agents
makes the safety specialist available through its delegation tool. The prompt
asks for delegation, and the model decides whether to call the tool. The
supervisor's retry limit is enforced by Python. Reviewer approval is a model
judgment. This project proposes incident response steps for an operator and
uses an in-memory backend for the planner's files.

## Run on Windows

Open PowerShell in the extracted `incident-agent-lab` directory.
Install Python 3.11 or newer first.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
.\.venv\Scripts\python.exe -m incident_lab --demo
.\.venv\Scripts\python.exe -m pytest -q
```

On macOS or Linux, create the environment with `python3 -m venv .venv`
and replace `.\.venv\Scripts\python.exe` with `.venv/bin/python`.

The scripted demo runs without an LLM after dependency installation. It shows
the real LangGraph routing with deterministic workers. Expect two draft and
review cycles followed by `Status: approved`.

## Run with Ollama

Start Ollama and ensure the model is present with `ollama list`. The default
is `qwen3:4b`. If it is missing, run `ollama pull qwen3:4b`.

```powershell
.\.venv\Scripts\python.exe -m incident_lab --model qwen3:4b "Kafka lag grew on three partitions after a traffic spike. Rebalances increased. What should we check first?"
```

The live path uses tool calling for runbook access, delegation, and structured
review. Tool-call reliability and speed depend on the Ollama model. Use
`--model` to select a different installed tool-capable model and `--base-url`
to point at a different Ollama endpoint. Defaults can also be set with
`OLLAMA_MODEL` and `OLLAMA_BASE_URL`. A run prints node progress to stderr
and the final report to stdout. Exit codes are 0 for approval, 2 for a run
flagged for human review, and 1 for a runtime error.

## Read the code

- `incident_lab/graph.py` defines shared state, edges, and the bounded loop.
- `incident_lab/workers.py` wires up the agents, tool, and offline stand-ins.
- `incident_lab/__main__.py` streams graph progress and prints the result.
- `tests/test_graph.py` covers first-pass approval, revision, and escalation.

Development verification used Python 3.12, LangChain 1.4.8, LangGraph 1.2.19,
Deep Agents 0.7.32, and langchain-ollama 1.1.0. The offline demo and tests ran
locally. Live workers initialized successfully. Running with an actual Ollama
model is required to evaluate model behavior.

## References

- [LangGraph Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api)
- [Deep Agents subagents](https://docs.langchain.com/oss/python/deepagents/subagents)
