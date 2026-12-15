<div align="center">

# 🧭 Google ADK — Deep Dive Learning Lab

**A hands-on journey through the Google Agent Development Kit (ADK) for Python — one concept, one tool, one working agent at a time.**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![ADK](https://img.shields.io/badge/google--adk-2.16.1-4285F4?logo=google&logoColor=white)
![LiteLLM](https://img.shields.io/badge/LiteLLM-1.113.5-6E4AFF)
![uv](https://img.shields.io/badge/managed%20with-uv-DE5FE9)
![Status](https://img.shields.io/badge/progress-1%20of%2019%20modules-yellow)

</div>

---

## 🗂️ Contents

- [About this repository](#-about-this-repository)
- [Current status](#-current-status)
- [Tech stack](#-tech-stack)
- [Getting started](#-getting-started)
- [Project structure](#-project-structure)
- [How to add a new module](#-how-to-add-a-new-module)
- [Learning roadmap](#-learning-roadmap)
- [Tool implementation tracker](#-tool-implementation-tracker)
- [Progress dashboard](#-progress-dashboard)
- [Cheatsheet](#-cheatsheet)
- [Core mental model](#-core-mental-model)
- [Resources](#-resources)
- [Conventions](#-conventions)

---

## 📖 About this repository

This repo is my **learning lab for Google ADK**. Instead of reading docs and forgetting them, I build a tiny, runnable agent for **every ADK concept and every tool type**, in order, and document what I learn along the way.

The goal is depth over breadth:

> Build it → run it in the ADK Dev UI → inspect the events → break it → fix it → write down the lesson.

Every module is a self-contained ADK app (a folder with `agent.py` + `__init__.py`) that exposes a `root_agent`, so the whole lab can be launched with a single `adk web` command and explored module by module.

### What "done" means for a module

A module is only checked off when it has:

- [ ] A working `agent.py` with a `root_agent`
- [ ] At least one realistic, non-trivial interaction tested in `adk web`
- [ ] A short `NOTES.md` explaining the API, gotchas, and when to use it
- [ ] The "what I'd use this for in production" takeaway

---

## ✅ Current status

| Module | Topic | Status |
|---|---|---|
| `chatbot/` | Baseline `LlmAgent` (LiteLLM → `openai/gpt-4o`) | ✅ Done |
| Everything else | See the [roadmap](#-learning-roadmap) | ⬜ Planned |

The `chatbot` agent is intentionally minimal — it's the "hello world" that proves the toolchain (uv, ADK CLI, LiteLLM, API keys) works end to end.

---

## 🧱 Tech stack

| Piece | Version | Why |
|---|---|---|
| Python | 3.12 | Required by `pyproject.toml` / `.python-version` |
| [`uv`](https://docs.astral.sh/uv/) | latest | Fast env + dependency management |
| [`google-adk`](https://pypi.org/project/google-adk/) | 2.16.1 | The framework itself |
| [`litellm`](https://pypi.org/project/litellm/) | 1.113.5 | Run non-Gemini models (OpenAI, Anthropic, local…) through ADK |
| [`google-genai`](https://pypi.org/project/google-genai/) | 3.9.0 | Native Gemini client (pulled in by ADK) |
| [`openai`](https://pypi.org/project/openai/) | 3.69.1 | Provider SDK used by LiteLLM |

---

## 🚀 Getting started

### 1. Prerequisites

- Python **3.12+**
- [`uv`](https://docs.astral.sh/uv/getting-started/installation/) installed
- An **OpenAI API key** (for the current `chatbot`) and/or a **Gemini API key** from [Google AI Studio](https://aistudio.google.com/app/apikey)

### 2. Install

```bash
# from the repo root
uv venv --python 3.12
source .venv/bin/activate
uv add google-adk litellm
```

> Already have the venv? Just run `uv sync` (once dependencies are recorded in `pyproject.toml`) or `uv add google-adk litellm`.

### 3. Configure keys

Keys are read from the **agent folder's** `.env` (not the repo root). Create it:

```bash
# chatbot/.env
GOOGLE_API_KEY="your-gemini-key"     # for native Gemini models
OPENAI_API_KEY="your-openai-key"     # for LiteLLM -> openai/gpt-4o
```

`.env` and `.adk/` are already git-ignored — **never commit keys**.

### 4. Run

```bash
# Interactive terminal chat
adk run chatbot

# Browser Dev UI (recommended while learning)
adk web --port 8000
```

Open <http://localhost:8000>, pick the agent in the top-left, and chat. The Dev UI is where the real learning happens — open the **Events** panel to see the model calls, tool calls, state changes, and raw events.

> ⚠️ `adk web` must be run from the **parent directory** that contains the agent folders. This repo root is that parent. The Dev UI is for development only — never ship it to production.

---

## 📁 Project structure

```
GoogleADK/
├── chatbot/                    # 00 · baseline LlmAgent (LiteLLM → gpt-4o)   ✅
│   ├── agent.py                #   root_agent lives here
│   ├── __init__.py             #   `from . import agent as agent`
│   └── .env                    #   local keys (git-ignored)
│
├── models/                     # 01 · Gemini vs LiteLLM vs Ollama, generation config
├── function_tools/             # 02 · plain functions as tools
├── tool_context/               # 03 · ToolContext: state, artifacts, auth
├── long_running_tools/         # 04 · LongRunningFunctionTool + resume
├── builtin_search/             # 05 · google_search, url_context, grounding
├── code_execution/             # 06 · BuiltInCodeExecutor
├── agent_tools/                # 07 · AgentTool / sub_agents
├── mcp_tools/                  # 08 · McpToolset (stdio / SSE / HTTP)
├── openapi_tools/              # 09 · OpenAPIToolset / RestApiTool
├── auth_tools/                 # 10 · OAuth / API-key auth for tools
├── human_in_the_loop/          # 11 · confirmations, get_user_choice
├── cloud_tools/                # 12 · BigQuery, GCS, Vertex AI Search, API Hub
├── third_party_tools/          # 13 · LangChain / CrewAI adapters
├── multi_agent/                # 14 · Sequential / Parallel / Loop + routing
├── state_memory_artifacts/     # 15 · sessions, state prefixes, memory, artifacts
├── callbacks_plugins/          # 16 · lifecycle callbacks + plugins
├── evaluation/                 # 17 · adk eval, eval sets, metrics
├── deployment/                 # 18 · api_server, Cloud Run, GKE, Agent Runtime
├── capstone/                   # 19 · multi-tool production-style agent
│
├── main.py                     # scratch / entrypoint
├── pyproject.toml              # uv project metadata
└── README.md                   # you are here
```

> Folder names are valid Python packages (no leading digits) so `adk web` can import them. The numbers are just reading order.

---

## ➕ How to add a new module

Every ADK app is a folder with two files:

```python
# my_module/__init__.py
from . import agent as agent
```

```python
# my_module/agent.py
from google.adk.agents.llm_agent import Agent

def my_tool(query: str) -> dict:
    """One-line docstring the LLM will read to decide when to call this."""
    return {"status": "success", "result": query}

root_agent = Agent(
    model="gemini-flash-latest",   # or LiteLlm(model="openai/gpt-4o")
    name="root_agent",
    description="What this agent does.",
    instruction="You are a helpful assistant. Use my_tool when ...",
    tools=[my_tool],
)
```

Then from the repo root: `adk run my_module` or `adk web`.

**Scaffold shortcut:** `adk create my_module` generates the template for you.

---

## 🗺️ Learning roadmap

### Phase 0 — Foundations & tooling
- [x] Python 3.12 + `uv` environment
- [x] Install `google-adk` + `litellm`
- [x] First `LlmAgent` (`chatbot/`)
- [x] Run via `adk run` and `adk web`
- [ ] Understand the core loop: **Agent → Runner → Session → Event → State**
- [ ] Inspect a full turn in the Dev UI Events panel
- [ ] Learn the CLI: `adk create`, `run`, `web`, `api_server`, `eval`, `deploy`

📚 [Technical overview](https://google.github.io/adk-docs/get-started/about/) · [Python quickstart](https://google.github.io/adk-docs/get-started/python/) · [Agent runtime](https://google.github.io/adk-docs/runtime/)

---

### Phase 1 — Models & prompting
- [ ] Native Gemini model (`gemini-flash-latest`)
- [ ] LiteLLM → OpenAI, and when to prefer it
- [ ] LiteLLM → local model via Ollama / vLLM
- [ ] Tune `generate_content_config` (temperature, `max_output_tokens`, top-p)
- [ ] `instruction` vs `global_instruction` vs `static_instruction`
- [ ] Structured output with `output_schema`
- [ ] Persist output into state with `output_key`
- [ ] Planners (ReAct-style) and when they help

📚 [Models for agents](https://google.github.io/adk-docs/agents/models/) · [Gemini](https://google.github.io/adk-docs/agents/models/google-gemini/) · [OpenAI](https://google.github.io/adk-docs/agents/models/openai/) · [LiteLLM](https://google.github.io/adk-docs/agents/models/litellm/) · [Ollama](https://google.github.io/adk-docs/agents/models/ollama/)

---

### Phase 2 — Tools, one by one ⭐ *(the core of this lab)*

This is the heart of the repo: implement **every major tool type** in its own module. See the full [tool tracker](#-tool-implementation-tracker) below for the API and docs for each.

- [ ] **Function tools** — plain Python functions, docstrings, typed params
- [ ] **ToolContext** — read/write session state, save/load artifacts, request credentials
- [ ] **Long-running tools** — async work that pauses and resumes
- [ ] **Google Search** — grounded, up-to-date answers
- [ ] **URL context** — let the model read a page you pass it
- [ ] **Code execution** — run generated Python with `BuiltInCodeExecutor`
- [ ] **Agent-as-tool** — wrap a sub-agent with `AgentTool`; compare with `sub_agents`
- [ ] **MCP tools** — connect an MCP server (`McpToolset`)
- [ ] **OpenAPI tools** — turn any OpenAPI spec into tools (`OpenAPIToolset`)
- [ ] **Tool authentication** — API key / OAuth via `AuthScheme` + `AuthCredential`
- [ ] **Action confirmation** — `require_confirmation=True` for destructive actions
- [ ] **User choice** — `get_user_choice` for branching dialogs
- [ ] **Cloud tools** — BigQuery, GCS, Vertex AI Search, API Hub
- [ ] **Third-party tools** — LangChain & CrewAI adapters
- [ ] **Artifacts & memory tools** — `load_artifacts`, `load_memory`, `preload_memory`

📚 [Custom tools](https://google.github.io/adk-docs/tools-custom/) · [Function tools](https://google.github.io/adk-docs/tools-custom/function-tools/) · [MCP tools](https://google.github.io/adk-docs/tools-custom/mcp-tools/) · [OpenAPI tools](https://google.github.io/adk-docs/tools-custom/openapi-tools/) · [Authentication](https://google.github.io/adk-docs/tools-custom/authentication/) · [Integrations catalog](https://google.github.io/adk-docs/integrations/)

---

### Phase 3 — Multi-agent systems
- [ ] `sub_agents` + LLM-driven `transfer_to_agent`
- [ ] `AgentTool` vs `sub_agents` (control vs delegation)
- [ ] `SequentialAgent` — deterministic pipeline
- [ ] `ParallelAgent` — fan-out / fan-in
- [ ] `LoopAgent` + `exit_loop`
- [ ] Custom `BaseAgent` for full control
- [ ] Agent routing and workflow patterns
- [ ] ADK 2.0 **graph workflows** (routes, data handling, retries, dynamic)

📚 [Agents](https://google.github.io/adk-docs/agents/) · [Multi-agent workflows](https://google.github.io/adk-docs/workflows/) · [Sequential](https://google.github.io/adk-docs/agents/workflow-agents/sequential-agents/) · [Loop](https://google.github.io/adk-docs/agents/workflow-agents/loop-agents/) · [Parallel](https://google.github.io/adk-docs/agents/workflow-agents/parallel-agents/) · [Graph workflows](https://google.github.io/adk-docs/graphs/)

---

### Phase 4 — State, sessions, memory & artifacts
- [ ] `Session` / `Event` / `State` mental model
- [ ] State prefixes: plain (session), `user:`, `app:`, `temp:`
- [ ] `InMemorySessionService` vs `DatabaseSessionService` vs `VertexAiSessionService`
- [ ] Long-term `Memory` across sessions
- [ ] Artifacts: save, load, version, list
- [ ] Context compaction & model context caching

📚 [Sessions](https://google.github.io/adk-docs/sessions/) · [State](https://google.github.io/adk-docs/sessions/state/) · [Events](https://google.github.io/adk-docs/events/) · [Memory](https://google.github.io/adk-docs/sessions/memory/) · [Artifacts](https://google.github.io/adk-docs/artifacts/)

---

### Phase 5 — Control, observability & safety
- [ ] Callbacks: before/after agent, model, tool (+ error callbacks)
- [ ] Plugins: logging, retry, guardrails, analytics
- [ ] Logging, metrics, traces (local + Cloud Trace)
- [ ] Guardrails and safety policies

📚 [Callbacks](https://google.github.io/adk-docs/callbacks/) · [Plugins](https://google.github.io/adk-docs/plugins/) · [Observability](https://google.github.io/adk-docs/observability/) · [Safety](https://google.github.io/adk-docs/safety/)

---

### Phase 6 — Evaluation
- [ ] Build an eval set of multi-turn conversations
- [ ] Run `adk eval`
- [ ] Score with criteria + LLM-as-judge
- [ ] User simulation & environment simulation
- [ ] Custom metrics
- [ ] Prompt/agent optimization

📚 [Evaluation](https://google.github.io/adk-docs/evaluate/) · [Criteria](https://google.github.io/adk-docs/evaluate/criteria/) · [User simulation](https://google.github.io/adk-docs/evaluate/user-sim/) · [Optimization](https://google.github.io/adk-docs/optimize/)

---

### Phase 7 — Production & advanced
- [ ] `adk api_server` and the REST API
- [ ] `adk deploy cloud_run`
- [ ] `adk deploy gke`
- [ ] `adk deploy agent_engine` (Agent Runtime)
- [ ] `adk deploy docker` locally
- [ ] A2A protocol (expose / consume agents)
- [ ] Live & voice agents (streaming, speech-to-speech)

📚 [API server](https://google.github.io/adk-docs/runtime/api-server/) · [Deployment](https://google.github.io/adk-docs/deploy/) · [Cloud Run](https://google.github.io/adk-docs/deploy/cloud-run/) · [GKE](https://google.github.io/adk-docs/deploy/gke/) · [Agent Runtime](https://google.github.io/adk-docs/deploy/agent-runtime/) · [A2A](https://google.github.io/adk-docs/a2a/) · [Live & voice](https://google.github.io/adk-docs/live/)

---

### Phase 8 — Capstone
- [ ] Combine ≥3 tool types + a multi-agent workflow + memory
- [ ] Add callbacks for guardrails and logging
- [ ] Write an eval set and hit a quality bar
- [ ] Deploy to Cloud Run with an API key gate

---

## 🧰 Tool implementation tracker

> One row = one runnable module. "Typical import" reflects the installed **ADK 2.16.1** API; extras are noted where a package must be installed first.

| # | Tool / capability | Typical import | Build | Docs | Status |
|---|---|---|---|---|---|
| 00 | `LlmAgent` baseline | `from google.adk.agents.llm_agent import Agent` | `chatbot/` | [link](https://google.github.io/adk-docs/agents/llm-agents/) | ✅ |
| 01 | Function tool | `from google.adk.tools import FunctionTool` | `function_tools/` | [link](https://google.github.io/adk-docs/tools-custom/function-tools/) | ⬜ |
| 02 | Tool context | `from google.adk.tools import ToolContext` | `tool_context/` | [link](https://google.github.io/adk-docs/tools-custom/function-tools/) | ⬜ |
| 03 | Long-running tool | `from google.adk.tools import LongRunningFunctionTool` | `long_running_tools/` | [link](https://google.github.io/adk-docs/tools-custom/function-tools/) | ⬜ |
| 04 | Google Search | `from google.adk.tools import google_search` | `builtin_search/` | [link](https://google.github.io/adk-docs/integrations/google-search/) | ⬜ |
| 05 | URL context | `from google.adk.tools import url_context` | `builtin_search/` | [link](https://google.github.io/adk-docs/grounding/) | ⬜ |
| 06 | Code execution | `from google.adk.code_executors import BuiltInCodeExecutor` | `code_execution/` | [link](https://google.github.io/adk-docs/integrations/code-execution/) | ⬜ |
| 07 | Agent-as-tool | `from google.adk.tools import AgentTool` | `agent_tools/` | [link](https://google.github.io/adk-docs/workflows/) | ⬜ |
| 08 | MCP tools | `from google.adk.tools import McpToolset` ⚠️ `pip install mcp` | `mcp_tools/` | [link](https://google.github.io/adk-docs/tools-custom/mcp-tools/) | ⬜ |
| 09 | OpenAPI tools | `from google.adk.tools.openapi_tool import OpenAPIToolset` | `openapi_tools/` | [link](https://google.github.io/adk-docs/tools-custom/openapi-tools/) | ⬜ |
| 10 | Tool auth | `from google.adk.auth import AuthScheme, AuthCredential` | `auth_tools/` | [link](https://google.github.io/adk-docs/tools-custom/authentication/) | ⬜ |
| 11 | Action confirmation | `FunctionTool(fn, require_confirmation=True)` | `human_in_the_loop/` | [link](https://google.github.io/adk-docs/tools-custom/confirmation/) | ⬜ |
| 12 | User choice | `from google.adk.tools import get_user_choice` | `human_in_the_loop/` | [link](https://google.github.io/adk-docs/human-input/user-choice/) | ⬜ |
| 13 | Transfer / sub-agents | `from google.adk.tools import transfer_to_agent` | `multi_agent/` | [link](https://google.github.io/adk-docs/workflows/collaboration/) | ⬜ |
| 14 | Loop exit | `from google.adk.tools import exit_loop` | `multi_agent/` | [link](https://google.github.io/adk-docs/agents/workflow-agents/loop-agents/) | ⬜ |
| 15 | Cloud: BigQuery / GCS | `google.adk.tools.bigquery`, `google.adk.tools` | `cloud_tools/` | [link](https://google.github.io/adk-docs/integrations/bigquery/) | ⬜ |
| 16 | Vertex AI Search | `from google.adk.tools import VertexAiSearchTool` | `cloud_tools/` | [link](https://google.github.io/adk-docs/integrations/agent-search/) | ⬜ |
| 17 | API Hub tools | `from google.adk.tools import APIHubToolset` | `cloud_tools/` | [link](https://google.github.io/adk-docs/integrations/apigee-api-hub/) | ⬜ |
| 18 | Google Apps toolsets | `from google.adk.tools.google_api_tool import GoogleApiToolset` ⚠️ `pip install google-adk[extensions]` | `cloud_tools/` | [link](https://google.github.io/adk-docs/integrations/google-api-toolsets/) | ⬜ |
| 19 | LangChain tools | `from google.adk.integrations.langchain import LangchainTool` ⚠️ `pip install langchain-core` | `third_party_tools/` | [link](https://google.github.io/adk-docs/integrations/langchain-tool/) | ⬜ |
| 20 | CrewAI tools | `from google.adk.integrations.crewai import CrewaiTool` ⚠️ `pip install google-adk[extensions]` | `third_party_tools/` | [link](https://google.github.io/adk-docs/integrations/crewai/) | ⬜ |
| 21 | Artifacts tool | `from google.adk.tools import load_artifacts` | `state_memory_artifacts/` | [link](https://google.github.io/adk-docs/artifacts/) | ⬜ |
| 22 | Memory tools | `from google.adk.tools import load_memory, preload_memory` | `state_memory_artifacts/` | [link](https://google.github.io/adk-docs/sessions/memory/) | ⬜ |

**Legend:** ✅ done · 🚧 in progress · ⬜ planned · ⚠️ requires an extra dependency

> **Dependency notes:** BigQuery/GCS tools need `google-cloud-bigquery` / `google-cloud-storage`; MCP needs `mcp`; Google Apps and CrewAI need `google-adk[extensions]`; LangChain needs `langchain-core`.
> The older `google.adk.tools.langchain_tool` / `crewai_tool` paths still import but are **deprecated in 2.16** — use `google.adk.integrations.langchain` / `google.adk.integrations.crewai` instead.

### Per-tool notes template

When you finish a tool module, append a short entry here so future-you remembers the sharp edges:

```markdown
### <tool name> — <module/>
- **API:** `...`
- **What it does well:**
- **Gotchas:**
- **When I'd use it in production:**
- **Working example:** `<module>/agent.py`
```

---

## 📊 Progress dashboard

| Phase | Focus | Modules | Done |
|---|---|---|---|
| 0 | Foundations & tooling | `chatbot/` | 1 / 1 |
| 1 | Models & prompting | `models/` | 0 / 1 |
| 2 | **Tools, one by one** | 16 modules | 0 / 16 |
| 3 | Multi-agent systems | `multi_agent/` | 0 / 1 |
| 4 | State, memory, artifacts | `state_memory_artifacts/` | 0 / 1 |
| 5 | Callbacks, plugins, observability | `callbacks_plugins/` | 0 / 1 |
| 6 | Evaluation | `evaluation/` | 0 / 1 |
| 7 | Production & advanced | `deployment/` | 0 / 1 |
| 8 | Capstone | `capstone/` | 0 / 1 |

---

## 🧾 Cheatsheet

### CLI

```bash
adk create my_agent                 # scaffold a new agent app
adk run my_agent                    # terminal chat
adk web --port 8000                 # browser Dev UI (run from parent dir)
adk api_server                      # FastAPI REST server
adk eval my_agent eval_set.json     # run evaluations
adk optimize                        # tune instructions
adk deploy cloud_run --project=P --region=R my_agent
adk deploy gke --project=P --region=R --cluster_name=C my_agent
adk deploy agent_engine --project=P --region=R my_agent
adk deploy docker my_agent          # local container
```

### Key imports

```python
# Agents
from google.adk.agents import Agent, LlmAgent
from google.adk.agents import SequentialAgent, ParallelAgent, LoopAgent

# Models
from google.adk.models.lite_llm import LiteLlm

# Tools
from google.adk.tools import (
    FunctionTool, LongRunningFunctionTool, ToolContext,
    AgentTool, google_search, url_context, get_user_choice,
    transfer_to_agent, exit_loop, load_artifacts, load_memory,
)

# Code execution
from google.adk.code_executors import BuiltInCodeExecutor

# Sessions / runners
from google.adk.runners import InMemoryRunner
from google.adk.sessions import InMemorySessionService, DatabaseSessionService
```

### Environment variables

| Variable | Used for |
|---|---|
| `GOOGLE_API_KEY` | Native Gemini models / Google AI Studio |
| `GOOGLE_GENAI_USE_ENTERPRISE` | Optional — Gemini Enterprise / Agent Platform routing |
| `OPENAI_API_KEY` | LiteLLM → `openai/*` models |
| `GOOGLE_CLOUD_PROJECT` / `GOOGLE_CLOUD_LOCATION` | Vertex AI / Google Cloud deployments |

> Put keys in `<agent>/.env`. They are loaded automatically when the agent starts.

---

## 🧠 Core mental model

```mermaid
sequenceDiagram
    participant U as User
    participant R as Runner
    participant S as Session / State
    participant A as LlmAgent
    participant T as Tool

    U->>R: message
    R->>S: load history + state
    R->>A: invoke with context
    A->>T: tool call (function / search / MCP / agent…)
    T-->>A: tool result
    A-->>R: events (text, tool calls, state deltas)
    R->>S: append events, persist state
    R-->>U: streamed response
```

- **Agent** — the worker (LLM-driven or deterministic workflow).
- **Tool** — how the agent *acts* on the world.
- **Session** — one conversation; holds **Events** (history) and **State** (working memory).
- **Memory** — cross-session long-term recall.
- **Artifact** — files/binaries attached to a session or user.
- **Runner** — the engine that drives the event loop.
- **Callback / Plugin** — hooks to observe or change behavior.

---

## 🔗 Resources

- 📘 **Official docs:** <https://google.github.io/adk-docs/>
- 🐍 **adk-python on GitHub:** <https://github.com/google/adk-python>
- 🧪 **Python quickstart:** <https://google.github.io/adk-docs/get-started/python/>
- 🧰 **Tools & integrations catalog:** <https://google.github.io/adk-docs/integrations/>
- 🧩 **Custom tools:** <https://google.github.io/adk-docs/tools-custom/>
- 📏 **CLI reference:** <https://google.github.io/adk-docs/api-reference/cli/>
- 🎓 **Tutorials:** [multi-tool agent](https://google.github.io/adk-docs/tutorials/multi-tool-agent/) · [agent team](https://google.github.io/adk-docs/tutorials/agent-team/)

---

## 📝 Conventions

- **One concept per module.** Keep agents small and focused.
- **Folder names are valid Python packages** (no leading digits) so `adk web` can discover them.
- **Keys never get committed.** `.env` and `.adk/` are git-ignored.
- **Document as you go.** Each module gets a short `NOTES.md` with API, gotchas, and a production takeaway.
- **Check the box only when it runs.** A module is done when it works in the Dev UI and the notes exist.

---

<div align="center">

*Built while learning Google ADK — one tool at a time.* 🚀

</div>
