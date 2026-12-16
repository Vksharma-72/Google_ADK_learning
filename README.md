<div align="center">

# 🧭 Google ADK — Deep Dive Learning Lab

**A hands-on journey through the Google Agent Development Kit (ADK) for Python — one concept, one tool, one working agent at a time.**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![ADK](https://img.shields.io/badge/google--adk-2.16.1-4285F4?logo=google&logoColor=white)
![LiteLLM](https://img.shields.io/badge/LiteLLM-1.113.5-6E4AFF)
![uv](https://img.shields.io/badge/managed%20with-uv-DE5FE9)
![Tools](https://img.shields.io/badge/tools%20phase-complete-brightgreen)
![MCP](https://img.shields.io/badge/MCP-complete-blue)
![Status](https://img.shields.io/badge/progress-9%20of%2019%20modules-yellow)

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

**Tools phase: complete. MCP section: complete.** Built-in tools, custom (function) tools, third-party library tools, the combined/refund demos, and two MCP agents (stdio + Streamable HTTP, including a custom MCP server) are all working.

| Module | What it demonstrates | Tools used | Status |
|---|---|---|---|
| `chatbot/` | Baseline `LlmAgent` via LiteLLM → `openai/gpt-4o` | — | ✅ Done |
| `world_clock_agent/` | Custom **function tool** with a typed signature + docstring | `get_current_time` | ✅ Done |
| `google_agent/` | **Built-in** Google Search grounding | `google_search` | ✅ Done |
| `code_exeution_agent/` | **Built-in** code execution (agent writes & runs Python) | `BuiltInCodeExecutor` | ✅ Done |
| `tavily_search_agent/` | **Third-party library tool** (LangChain → Tavily) | `LangchainTool(TavilySearch)` | ✅ Done |
| `combinde_tool_agent/` | One agent combining **built-in + third-party + function + code exec** | `google_search`, Tavily, `get_current_time`, `BuiltInCodeExecutor` | ✅ Done |
| `refund_agent/` | **Function tools + `ToolContext` state + action confirmation** over SQLite | 6 function tools, `ToolContext`, `request_confirmation` | ✅ Done |
| `mcp_agent/` | **MCP tools** — local filesystem server (stdio) + GitHub MCP (Streamable HTTP) | 2× `McpToolset` | ✅ Done |
| `coding_agent/` | **MCP coding agent** — filesystem + custom shell server + GitHub, with tool filters and approvals | 4× `McpToolset`, `tool_filter`, `require_confirmation` | ✅ Done |

> Folder names are kept exactly as built (including `code_exeution_agent` and `combinde_tool_agent`) so `adk web` keeps discovering them. The MCP modules need **Node.js / `npx`** and a GitHub token.

### What each completed module teaches

- **`world_clock_agent`** — how a plain Python function becomes a tool: name, type hints, and docstring are the contract the model sees.
- **`google_agent`** — server-side built-in tools: no local code runs; Gemini grounds answers with Google Search.
- **`code_exeution_agent`** — `code_executor=` (not `tools=`) is where execution goes; the model writes code, the executor runs it.
- **`tavily_search_agent`** — wrapping an ecosystem tool with `LangchainTool`, plus the `langchain-tavily` dependency.
- **`combinde_tool_agent`** — tool *selection*: one agent with four capabilities, and `include_server_side_tool_invocations=True` so built-ins work alongside client tools.
- **`refund_agent`** — stateful multi-tool workflow: `ToolContext.state` remembers the student, `request_confirmation` gates the destructive action, and SQLite holds the data.
- **`mcp_agent`** — both MCP transports in one agent: **stdio** for a local `npx` filesystem server, **Streamable HTTP** for the remote GitHub MCP server with a bearer token.
- **`coding_agent`** — production-style MCP: `tool_filter` to expose only safe tools, a **callable `require_confirmation`** that approves tests/`git status` but gates everything else, a **custom MCP server** (`server/shell_server.py`), and a `workspace/` scoped for both local servers.

The `chatbot` agent stays intentionally minimal — it's the "hello world" that proves the toolchain (uv, ADK CLI, LiteLLM, API keys) works end to end.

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
| [`langchain-tavily`](https://pypi.org/project/langchain-tavily/) | ≥ 0.2.18 | Third-party web-search tool wrapped with `LangchainTool` |
| `sqlite3` (stdlib) | 3.12 | Local DB behind the `refund_agent` demo |
| [`google-adk[mcp]`](https://pypi.org/project/google-adk/) | 2.16.1 | Extra that pulls in the MCP client SDK for `McpToolset` |
| [`mcp`](https://pypi.org/project/mcp/) | 2.3.0 | MCP client/server SDK (used by `mcp_agent`, `coding_agent`) |
| [`python-dotenv`](https://pypi.org/project/python-dotenv/) | 1.2.4 | Loads each MCP module's `.env` |
| [Node.js](https://nodejs.org/) / `npx` | 18+ | Runs the `@modelcontextprotocol/server-filesystem` MCP server |

---

## 🚀 Getting started

### 1. Prerequisites

- Python **3.12+**
- [`uv`](https://docs.astral.sh/uv/getting-started/installation/) installed
- A **Gemini API key** from [Google AI Studio](https://aistudio.google.com/app/apikey) (most modules use `gemini-3.5-flash`; `chatbot`/`coding_agent` also use OpenAI via LiteLLM)
- **Node.js 18+** with `npx` — required by the MCP filesystem server (`mcp_agent`, `coding_agent`)
- Optional: an **OpenAI API key**, a **Tavily API key**, and a **fine-grained GitHub PAT** (for the MCP GitHub server)

### 2. Install

```bash
# from the repo root
uv sync
source .venv/bin/activate
```

`uv sync` installs what is recorded in `pyproject.toml` (`google-adk[mcp]`, `langchain-tavily`) from `uv.lock`. The LiteLLM modules (`chatbot/`, `coding_agent/`) also need `litellm`, which is installed here but **not yet declared** in `pyproject.toml`:

```bash
uv add litellm   # required for the LiteLLM modules; or: uv pip install litellm
```

Creating the environment from scratch:

```bash
uv venv --python 3.12
uv add "google-adk[mcp]" litellm langchain-tavily
```

> The MCP filesystem server runs through `npx`, which downloads the package on first use. If it times out, run `npx -y @modelcontextprotocol/server-filesystem .` once in a terminal, then retry.

### 3. Configure keys

Keys are read from the **agent folder's** `.env` (not the repo root). Create it per module:

```bash
# e.g. google_agent/.env
GOOGLE_API_KEY="your-gemini-key"     # Gemini models & built-in Google Search

# e.g. chatbot/.env
OPENAI_API_KEY="your-openai-key"     # LiteLLM -> openai/gpt-4o

# e.g. tavily_search_agent/.env
TAVILY_API_KEY="your-tavily-key"     # LangChain Tavily search

# e.g. mcp_agent/.env
GITHUB_TOKEN="your-fine-grained-pat" # GitHub MCP server (Streamable HTTP)

# e.g. coding_agent/.env
GITHUB_PAT="your-fine-grained-pat"   # GitHub MCP read/write tools (optional)
```

`.env` and `.adk/` are already git-ignored — **never commit keys**.

### 4. Set up the refund demo database

`refund_agent` reads from SQLite. Create the sample DB once (the script refuses to overwrite an existing one):

```bash
python refund_agent/setup_database.py   # writes refund_agent/campusx.db
```

### 5. Run

```bash
# Interactive terminal chat (any module)
adk run chatbot
adk run world_clock_agent
adk run google_agent
adk run code_exeution_agent
adk run tavily_search_agent
adk run combinde_tool_agent
adk run refund_agent
adk run mcp_agent
adk run coding_agent

# Browser Dev UI — pick any agent from the top-left
adk web --port 8000
```

Open <http://localhost:8000>, pick the agent in the top-left, and chat. The Dev UI is where the real learning happens — open the **Events** panel to see the model calls, tool calls, state changes, and raw events.

> ⚠️ `adk web` must be run from the **parent directory** that contains the agent folders. This repo root is that parent. The Dev UI is for development only — never ship it to production.

---

## 📁 Project structure

```
GoogleADK/
├── chatbot/                    # 00 · baseline LlmAgent (LiteLLM → openai/gpt-4o)   ✅
├── world_clock_agent/          # 01 · function tool: get_current_time                ✅
├── google_agent/               # 02 · built-in Google Search grounding                 ✅
├── code_exeution_agent/        # 03 · built-in code execution (BuiltInCodeExecutor)   ✅
├── tavily_search_agent/        # 04 · third-party LangChain tool (TavilySearch)       ✅
├── combinde_tool_agent/        # 05 · combined: search + Tavily + function + code exec ✅
├── refund_agent/               # 06 · function tools + ToolContext + confirmation    ✅
│   ├── agent.py                #   root_agent (CampusX refund demo)
│   ├── data_tools.py           #   6 tools, state, request_confirmation
│   ├── setup_database.py       #   creates campusx.db
│   └── campusx.db              #   sample SQLite data
│
├── mcp_agent/                  # 07 · MCP: stdio filesystem + HTTP GitHub            ✅
│   ├── agent.py                #   2× McpToolset (Stdio + StreamableHTTP)
│   └── files/                  #   local files exposed to the filesystem server
│
├── coding_agent/               # 08 · MCP coding agent (filters + approvals)          ✅
│   ├── agent.py                #   filesystem + shell + GitHub toolsets
│   ├── server/shell_server.py  #   custom MCP server (allowlisted commands)
│   └── workspace/              #   sandbox the agent edits & tests
│
├── models/                     # planned · Gemini vs LiteLLM vs Ollama, config
├── long_running_tools/         # planned · LongRunningFunctionTool + resume
├── agent_tools/                # planned · AgentTool / sub_agents
├── openapi_tools/              # planned · OpenAPIToolset / RestApiTool
├── auth_tools/                 # planned · OAuth / API-key auth for tools
├── cloud_tools/                # planned · BigQuery, GCS, Vertex AI Search, API Hub
├── crewai_tools/               # planned · CrewAI adapter
├── multi_agent/                # planned · Sequential / Parallel / Loop + routing
├── state_memory_artifacts/     # planned · sessions, state prefixes, memory, artifacts
├── callbacks_plugins/          # planned · lifecycle callbacks + plugins
├── evaluation/                 # planned · adk eval, eval sets, metrics
├── deployment/                 # planned · api_server, Cloud Run, GKE, Agent Runtime
├── capstone/                   # planned · multi-tool production-style agent
│
├── main.py                     # scratch / entrypoint
├── pyproject.toml              # uv project metadata (google-adk, langchain-tavily)
├── uv.lock                     # locked dependency graph
└── README.md                   # you are here
```

> Folder names are valid Python packages (no leading digits) so `adk web` can import them. The numbers are just reading order. The existing folder names are kept as-is (`code_exeution_agent`, `combinde_tool_agent`) so nothing breaks. `coding_agent/workspace/` is the only folder its MCP tools may touch, and the MCP modules require `npx`.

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
    model="gemini-3.5-flash",      # or LiteLlm(model="openai/gpt-4o")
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
- [x] Native Gemini model (`gemini-3.5-flash`)
- [x] LiteLLM → OpenAI, and when to prefer it (`chatbot/`)
- [ ] LiteLLM → local model via Ollama / vLLM
- [x] Tune `generate_content_config` (temperature, `max_output_tokens`, `tool_config`)
- [ ] `instruction` vs `global_instruction` vs `static_instruction`
- [ ] Structured output with `output_schema`
- [ ] Persist output into state with `output_key`
- [ ] Planners (ReAct-style) and when they help

📚 [Models for agents](https://google.github.io/adk-docs/agents/models/) · [Gemini](https://google.github.io/adk-docs/agents/models/google-gemini/) · [OpenAI](https://google.github.io/adk-docs/agents/models/openai/) · [LiteLLM](https://google.github.io/adk-docs/agents/models/litellm/) · [Ollama](https://google.github.io/adk-docs/agents/models/ollama/)

---

### Phase 2 — Tools, one by one ⭐ *(the core of this lab)*

**Status: tools + MCP complete** — built-in, custom (function), third-party library, and MCP tools (stdio + Streamable HTTP, including a custom server, tool filters, and approvals) are all built. The unchecked rows are the remaining advanced integrations.

- [x] **Function tools** — plain Python functions, docstrings, typed params (`world_clock_agent/`, `refund_agent/`)
- [x] **ToolContext (state)** — persist the selected student in `tool_context.state` (`refund_agent/`)
- [ ] **ToolContext (artifacts & credentials)** — save/load artifacts, request credentials
- [ ] **Long-running tools** — async work that pauses and resumes
- [x] **Google Search** — grounded, up-to-date answers (`google_agent/`)
- [ ] **URL context** — let the model read a page you pass it
- [x] **Code execution** — run generated Python with `BuiltInCodeExecutor` (`code_exeution_agent/`)
- [ ] **Agent-as-tool** — wrap a sub-agent with `AgentTool`; compare with `sub_agents`
- [x] **MCP tools (stdio + Streamable HTTP)** — local filesystem server + remote GitHub server (`mcp_agent/`)
- [x] **MCP tool filters & approvals** — `tool_filter` + callable `require_confirmation` (`coding_agent/`)
- [x] **Custom MCP server** — `server/shell_server.py` exposing allowlisted shell tools (`coding_agent/`)
- [ ] **OpenAPI tools** — turn any OpenAPI spec into tools (`OpenAPIToolset`)
- [ ] **Tool authentication** — API key / OAuth via `AuthScheme` + `AuthCredential`
- [x] **Action confirmation** — `tool_context.request_confirmation` gates `request_refund` (`refund_agent/`)
- [ ] **User choice** — `get_user_choice` for branching dialogs
- [ ] **Cloud tools** — BigQuery, GCS, Vertex AI Search, API Hub
- [x] **Third-party tools (LangChain)** — Tavily search via `LangchainTool` (`tavily_search_agent/`)
- [ ] **Third-party tools (CrewAI)** — CrewAI adapter
- [x] **Combined agent** — built-in + third-party + function + code exec together (`combinde_tool_agent/`)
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
| 01 | Function tool | `from google.adk.tools import FunctionTool` | `world_clock_agent/`, `refund_agent/` | [link](https://google.github.io/adk-docs/tools-custom/function-tools/) | ✅ |
| 02 | Tool context (state) | `from google.adk.tools import ToolContext` | `refund_agent/` | [link](https://google.github.io/adk-docs/tools-custom/function-tools/) | ✅ |
| 03 | Long-running tool | `from google.adk.tools import LongRunningFunctionTool` | `long_running_tools/` | [link](https://google.github.io/adk-docs/tools-custom/function-tools/) | ⬜ |
| 04 | Google Search | `from google.adk.tools import google_search` | `google_agent/`, `combinde_tool_agent/` | [link](https://google.github.io/adk-docs/integrations/google-search/) | ✅ |
| 05 | URL context | `from google.adk.tools import url_context` | `builtin_search/` | [link](https://google.github.io/adk-docs/grounding/) | ⬜ |
| 06 | Code execution | `from google.adk.code_executors import BuiltInCodeExecutor` | `code_exeution_agent/`, `combinde_tool_agent/` | [link](https://google.github.io/adk-docs/integrations/code-execution/) | ✅ |
| 07 | Agent-as-tool | `from google.adk.tools import AgentTool` | `agent_tools/` | [link](https://google.github.io/adk-docs/workflows/) | ⬜ |
| 08 | MCP tools | `from google.adk.tools.mcp_tool import McpToolset` ⚠️ needs Node/`npx` (`google-adk[mcp]`) | `mcp_agent/`, `coding_agent/` | [link](https://google.github.io/adk-docs/tools-custom/mcp-tools/) | ✅ |
| 09 | OpenAPI tools | `from google.adk.tools.openapi_tool import OpenAPIToolset` | `openapi_tools/` | [link](https://google.github.io/adk-docs/tools-custom/openapi-tools/) | ⬜ |
| 10 | Tool auth | `from google.adk.auth import AuthScheme, AuthCredential` | `auth_tools/` | [link](https://google.github.io/adk-docs/tools-custom/authentication/) | ⬜ |
| 11 | Action confirmation | `tool_context.request_confirmation(...)` | `refund_agent/` | [link](https://google.github.io/adk-docs/tools-custom/confirmation/) | ✅ |
| 12 | User choice | `from google.adk.tools import get_user_choice` | `human_in_the_loop/` | [link](https://google.github.io/adk-docs/human-input/user-choice/) | ⬜ |
| 13 | Transfer / sub-agents | `from google.adk.tools import transfer_to_agent` | `multi_agent/` | [link](https://google.github.io/adk-docs/workflows/collaboration/) | ⬜ |
| 14 | Loop exit | `from google.adk.tools import exit_loop` | `multi_agent/` | [link](https://google.github.io/adk-docs/agents/workflow-agents/loop-agents/) | ⬜ |
| 15 | Cloud: BigQuery / GCS | `google.adk.tools.bigquery`, `google.adk.tools` | `cloud_tools/` | [link](https://google.github.io/adk-docs/integrations/bigquery/) | ⬜ |
| 16 | Vertex AI Search | `from google.adk.tools import VertexAiSearchTool` | `cloud_tools/` | [link](https://google.github.io/adk-docs/integrations/agent-search/) | ⬜ |
| 17 | API Hub tools | `from google.adk.tools import APIHubToolset` | `cloud_tools/` | [link](https://google.github.io/adk-docs/integrations/apigee-api-hub/) | ⬜ |
| 18 | Google Apps toolsets | `from google.adk.tools.google_api_tool import GoogleApiToolset` ⚠️ `pip install google-adk[extensions]` | `cloud_tools/` | [link](https://google.github.io/adk-docs/integrations/google-api-toolsets/) | ⬜ |
| 19 | LangChain tools | `from google.adk.integrations.langchain import LangchainTool` ⚠️ needs `langchain-core` | `tavily_search_agent/`, `combinde_tool_agent/` | [link](https://google.github.io/adk-docs/integrations/langchain-tool/) | ✅ |
| 20 | CrewAI tools | `from google.adk.integrations.crewai import CrewaiTool` ⚠️ `pip install google-adk[extensions]` | `crewai_tools/` | [link](https://google.github.io/adk-docs/integrations/crewai/) | ⬜ |
| 21 | Artifacts tool | `from google.adk.tools import load_artifacts` | `state_memory_artifacts/` | [link](https://google.github.io/adk-docs/artifacts/) | ⬜ |
| 22 | Memory tools | `from google.adk.tools import load_memory, preload_memory` | `state_memory_artifacts/` | [link](https://google.github.io/adk-docs/sessions/memory/) | ⬜ |

**Legend:** ✅ done · 🚧 in progress · ⬜ planned · ⚠️ requires an extra dependency

> **Dependency notes:** BigQuery/GCS tools need `google-cloud-bigquery` / `google-cloud-storage`; MCP SDK is bundled via `google-adk[mcp]` (`pyproject.toml` records it) and the filesystem server needs Node.js/`npx`; Google Apps and CrewAI need `google-adk[extensions]`; LangChain needs `langchain-core`.
> The older `google.adk.tools.langchain_tool` / `crewai_tool` paths still import but are **deprecated in 2.16** — use `google.adk.integrations.langchain` / `google.adk.integrations.crewai` instead (the built `tavily_search_agent/` and `combinde_tool_agent/` currently use the older path and still work).

### Completed tool modules — key takeaway per module

- **`world_clock_agent/`** — plain function → `tools=[get_current_time]`; docstring + type hints drive the tool schema.
- **`google_agent/`** — built-in `google_search`; server-side grounding, no local code.
- **`code_exeution_agent/`** — `code_executor=BuiltInCodeExecutor()` (separate from `tools=`); model writes and runs Python.
- **`tavily_search_agent/`** — `LangchainTool(tool=TavilySearch(...))` wraps a third-party library tool.
- **`combinde_tool_agent/`** — one agent with 4 tools/capabilities; `ToolConfig(include_server_side_tool_invocations=True)` lets built-ins coexist with client tools.
- **`refund_agent/`** — 6 function tools + `ToolContext.state` for the selected student + `tool_context.request_confirmation(...)` before writing the refund request, with SQLite persistence.
- **`mcp_agent/`** — MCP over both transports: `McpToolset` with `StdioConnectionParams` (`npx -y @modelcontextprotocol/server-filesystem files/`) and `StreamableHTTPConnectionParams` (GitHub MCP with bearer auth).
- **`coding_agent/`** — `McpToolset` at scale: `tool_filter` allowlists, a **callable `require_confirmation`** policy, a locally written MCP server (`server/shell_server.py`), and a scoped `workspace/`.

### MCP deep dive (completed)

`mcp_agent/agent.py` and `coding_agent/agent.py` cover the full `McpToolset` surface:

| Server | Transport | Purpose | Confirmation |
|---|---|---|---|
| `@modelcontextprotocol/server-filesystem` (`npx`) | local **stdio** | list/read/write files under a folder | no — scoped to the folder |
| GitHub MCP (`https://api.githubcopilot.com/mcp/`) | **Streamable HTTP** | repos, branches, issues, PRs | reads free, writes gated |
| `coding_agent/server/shell_server.py` (custom) | local **stdio** | run allowlisted `pytest` / `python` / `pip` / `git` in `workspace/` | callable policy |

Key APIs learned:

```python
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import (
    StdioConnectionParams, StreamableHTTPConnectionParams,
)
from mcp import StdioServerParameters

# Local stdio server
McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(command="npx", args=["-y", "..."]),
        timeout=60,
    ),
    tool_filter=["read_text_file", "write_file"],        # expose only safe tools
    require_confirmation=True,                           # always ask
)

# Remote Streamable HTTP server
McpToolset(
    connection_params=StreamableHTTPConnectionParams(
        url="https://api.githubcopilot.com/mcp/",
        headers={"Authorization": f"Bearer {token}"},
    ),
    require_confirmation=lambda command=None, **_: (
        False if command and command.startswith(("pytest", "git status")) else True
    ),
)
```

- **Callable confirmation** receives the tool's arguments, so approval can depend on *what* is being run (allow tests/read-only git, gate everything else).
- **Custom MCP server** on the Python MCP SDK: subclass/instantiate `MCPServer` (2.x) or `FastMCP` (1.x) and decorate functions with `@mcp.tool()`.
- **Gotchas:** first `npx` run downloads the filesystem server (pre-run it if it times out); don't use `adk web --reload_agents` with a workspace inside the agent folder; never commit tokens.

### Per-tool notes template

When you finish a new tool module, append a short entry so future-you remembers the sharp edges:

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

| Phase | Focus | Modules built | Checklist |
|---|---|---|---|
| 0 | Foundations & tooling | `chatbot/` | 4 / 7 |
| 1 | Models & prompting | `chatbot/` (LiteLLM), all Gemini agents | 3 / 8 |
| 2 | **Tools, one by one** | `world_clock_agent/`, `google_agent/`, `code_exeution_agent/`, `tavily_search_agent/`, `combinde_tool_agent/`, `refund_agent/`, `mcp_agent/`, `coding_agent/` | 10 / 20 |
| 3 | Multi-agent systems | — | 0 / 8 |
| 4 | State, memory, artifacts | (`ToolContext.state` covered in `refund_agent/`) | 0 / 6 |
| 5 | Callbacks, plugins, observability | — | 0 / 4 |
| 6 | Evaluation | — | 0 / 6 |
| 7 | Production & advanced | — | 0 / 7 |
| 8 | Capstone | — | 0 / 4 |

**Tool tracker rows complete: 8 / 23** (`chatbot`, function tool, ToolContext state, Google Search, code execution, MCP tools, action confirmation, LangChain).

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

# Third-party (LangChain)
from google.adk.integrations.langchain import LangchainTool
from langchain_tavily import TavilySearch

# MCP (stdio + Streamable HTTP)
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import (
    StdioConnectionParams, StreamableHTTPConnectionParams,
)
from mcp import StdioServerParameters

# Sessions / runners
from google.adk.runners import InMemoryRunner
from google.adk.sessions import InMemorySessionService, DatabaseSessionService
```

### Environment variables

| Variable | Used for |
|---|---|
| `GOOGLE_API_KEY` | Native Gemini models / Google AI Studio (used by most modules) |
| `GOOGLE_GENAI_USE_ENTERPRISE` | Optional — Gemini Enterprise / Agent Platform routing |
| `OPENAI_API_KEY` | LiteLLM → `openai/*` models (`chatbot/`) |
| `TAVILY_API_KEY` | LangChain Tavily search (`tavily_search_agent/`, `combinde_tool_agent/`) |
| `GITHUB_TOKEN` | GitHub MCP server bearer auth (`mcp_agent/`) |
| `GITHUB_PAT` | GitHub MCP read/write tools (`coding_agent/`) |
| `WORKSPACE_DIR` | Optional override for `coding_agent`'s workspace folder |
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
- 🔌 **MCP tools:** <https://google.github.io/adk-docs/tools-custom/mcp-tools/> · [MCP spec](https://modelcontextprotocol.io/)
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
