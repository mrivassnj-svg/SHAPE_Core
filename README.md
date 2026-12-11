# SHAPE — Self-Healing Autonomous Programming Engine

**Group 3 | ITAI2376-14562**

| Name | Role |
|---|---|
| Michael Rivas | Lead Developer / Architecture |
| Cherluk Sumdin | RL Feedback Module / Testing |
| Olubukola Kukoyi | Tools Integration / Documentation |
| Taki Eddine Boubekri | Safety Module / Setup & Deployment |

---

## What is SHAPE?

SHAPE is an **offline AI coding agent** that runs on any Linux machine (laptop, desktop, server, or SBC). It uses:

- **A custom ReAct loop** written in plain Python for reasoning and tool orchestration (no agent framework)
- **Ollama** running **CodeLlama 7B** locally — no internet, no API keys required
- **Four integrated tools**: code executor, linter, file manager, and doc search
- A **prompt-conditioning feedback loop** that adjusts agent behaviour from user ratings (1–5 stars)

---

## Implemented vs described

The table below distinguishes what is **implemented and tested**, what is **implemented but not fully tested**, and what is **described as future work** — so the status of every component is explicit.

| Component | Status | Evidence |
|---|---|---|
| Custom ReAct loop (Thought/Action/Observation) | ✅ Implemented & tested | `shape/agent.py`; `tests/test_reliability.py::TestReActLoopReliability` |
| InputGuard safety screen (pre-LLM regex) | ✅ Implemented & tested | `shape/safety.py`; 11 patterns; `tests/test_agent.py`, `test_stage_03_tools.py` |
| Linter tool (pyflakes via subprocess) | ✅ Implemented & tested | `shape/tools/linter.py`; `tests/test_tools.py::TestLinter` |
| Code executor (subprocess, 10 s timeout) | ✅ Implemented & tested | `shape/tools/code_executor.py`; `tests/test_tools.py::TestCodeExecutor` |
| File manager (read/write/list, path traversal blocked) | ✅ Implemented & tested | `shape/tools/file_manager.py`; `tests/test_reliability.py::TestFileManagerSecurity` |
| Doc search keyword fallback | ✅ Implemented & tested | `shape/tools/doc_search.py`; `tests/test_reliability.py::TestDocSearchFallback` |
| Sliding-window conversation memory | ✅ Implemented & tested | `shape/memory.py`; `tests/test_agent.py::TestMemoryTrimming` |
| RL feedback loop (prompt-conditioning) | ✅ Implemented & tested | `shape/rewards.py`; `tests/test_reliability.py::TestFeedbackSystemPromptDifference` |
| Offline FAISS doc search (all-MiniLM-L6-v2) | ✅ Implemented; index not pre-built | `shape/tools/doc_search.py`; build with `python -m shape.tools.doc_search --build` |
| Self-healing enforcement | ⚠️ Not enforced | The agent *can* retry after a failed execution, but only if CodeLlama chooses to. No hard retry policy is implemented. See note below. |
| OS-level process isolation | ⚠️ Subprocess, not namespace | Code runs in a child process via `subprocess.run()`. It is not sandboxed with seccomp, cgroups, or a container. See security note below. |
| Model fine-tuning from feedback | ❌ Not implemented | Feedback adjusts the *system prompt* only. No model weights are updated. |

---

## Security notes

### Code execution isolation

The `code_executor` tool runs user-submitted code in a **child process** using `subprocess.run([sys.executable, tmp_file], timeout=10)`. This provides:

- ✅ Timeout enforcement (hard kill after N seconds)
- ✅ Separation from agent internals (code cannot access `self`, tools, or memory)
- ✅ Output capture and size cap (4 KB)
- ⚠️ **Not** an OS-level sandbox: the child process inherits the user's filesystem permissions and environment variables. It can read files outside `workspace/` if it uses absolute paths directly in the executed code. For untrusted code, run SHAPE inside a container or VM.

### File manager path safety

`file_manager` resolves all paths with `Path.resolve()` and then calls `target.relative_to(self.workspace)`. This blocks:

- ✅ `../` traversal sequences
- ✅ Absolute paths that escape the workspace
- ✅ Symlinks that resolve outside the workspace
- ✅ Prefix-confusion attacks (e.g. `/tmp/ws` vs `/tmp/ws_evil`)

### Self-healing caveat

The name "Self-Healing" describes an emergent capability: when CodeLlama lints code, sees an error, then rewrites and re-runs it, the multi-step process resembles self-healing. This behaviour depends entirely on the LLM's output format. **No automatic retry policy is enforced in code.** The README and notebooks state this explicitly.

---

## Architecture

```
User Input
    │
    ▼
┌─────────────┐
│  InputGuard │  ← Safety screening (blocked patterns, out-of-scope)
│             │    Runs before the LLM. Blocked inputs never reach Ollama.
└──────┬──────┘
       │
       ▼
┌──────────────────────────────────────────────────────┐
│  SHAPEAgent.run()  — shape/agent.py                  │
│                                                       │
│  SystemMessage = REACT_SYSTEM + RL policy hint        │
│  for step in range(max_iterations):                   │
│    response = llm.invoke(messages)                    │
│    parsed   = parse_llm_output(response.content)     │
│      ├── Action   → tool.invoke(input) → Observation │
│      └── Final Answer → break                        │
│                                                       │
│  Tools:                                               │
│    • code_executor  (subprocess, 10 s timeout)        │
│    • linter         (pyflakes static analysis)        │
│    • file_manager   (read/write workspace files)      │
│    • doc_search     (FAISS primary / keyword fallback)│
└──────┬───────────────────────────────────────────────┘
       │
       ▼
┌──────────────────┐
│  FeedbackMemory  │  ← User rates 1–5 → rolling avg (window=20)
│  shape/rewards   │    → policy hint injected into next SystemMessage
└──────────────────┘
```

---

## Setup

### Option A — Google Colab (no install)

Open any notebook in `notebooks/` directly in Colab. The first cell clones the repo and installs dependencies automatically.

### Option B — Local (fully offline after setup)

```bash
git clone https://github.com/mrivassnj-svg/SHAPE_Core.git
cd SHAPE_Core
chmod +x setup.sh && ./setup.sh   # one-time setup — requires internet
```

`setup.sh` pre-downloads everything SHAPE needs:

| Component | Size | Stored at |
|---|---|---|
| Python packages | ~200 MB | `.venv/` |
| Ollama runtime | ~50 MB | system |
| CodeLlama 7B model | ~3.8 GB | `~/.ollama/models/` |
| `all-MiniLM-L6-v2` embeddings | ~80 MB | `~/.cache/shape_embeddings/` |

**After `setup.sh` completes, internet is no longer required:**

```bash
ollama serve &                     # start local LLM server
python main.py                     # run SHAPE
python main.py --verbose           # show each ReAct step
```

> **How offline mode is enforced:** `doc_search.py` sets `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1` at import time, preventing any Hugging Face network call. Ollama only communicates with `localhost:11434`.

---

## Configuration (`config.yaml`)

| Key | Default | Description |
|---|---|---|
| `model` | `codellama` | Ollama model name |
| `ollama_url` | `http://localhost:11434` | Ollama API base URL |
| `temperature` | `0.2` | LLM temperature |
| `context_window` | `4096` | Token context window |
| `memory_window` | `6` | Conversation turns kept in memory |
| `max_iterations` | `8` | Max ReAct loop iterations per request |
| `executor_timeout` | `10` | Code execution hard timeout (seconds) |
| `feedback_path` | `data/feedback.jsonl` | Persistent feedback history |
| `workspace_dir` | `workspace` | Sandboxed file I/O directory |
| `doc_index_path` | `data/doc_index` | FAISS index directory |
| `docs_dir` | `data/docs` | Source docs for index building |

---

## Project Structure

```
SHAPE_Core/
├── main.py                  # CLI entry point
├── config.yaml              # Runtime configuration
├── requirements.txt
├── verify_build.sh          # Standalone Kali build & test script
├── shape/
│   ├── __init__.py
│   ├── agent.py             # SHAPEAgent — custom ReAct loop
│   ├── parser.py            # parse_llm_output() — 3 branches
│   ├── memory.py            # Sliding-window conversation memory
│   ├── prompts.py           # REACT_SYSTEM prompt template
│   ├── rewards.py           # FeedbackMemory — prompt-conditioning RL loop
│   ├── feedback.py          # Compatibility shim → rewards.py
│   ├── safety.py            # InputGuard — pre-LLM regex screen
│   └── tools/
│       ├── __init__.py
│       ├── code_executor.py # Subprocess Python execution (timeout, cap)
│       ├── linter.py        # pyflakes static analysis
│       ├── file_manager.py  # Workspace file I/O (traversal + symlink safe)
│       └── doc_search.py    # FAISS primary / keyword fallback
├── notebooks/               # Four Jupyter notebooks (Colab or local)
├── tests/
│   ├── test_agent.py        # Safety, memory, rewards
│   ├── test_parser.py       # Parser — all 3 branches
│   ├── test_tools.py        # Tools — all error paths
│   ├── test_reliability.py  # ReAct loop recovery, symlink escape, doc fallback, RL proof
│   ├── test_stage_01_foundation.py
│   ├── test_stage_02_agent.py
│   ├── test_stage_03_tools.py
│   └── test_stage_04_integration.py
├── data/
│   ├── docs/                # Place .md doc files here for indexing
│   └── feedback.jsonl       # Persistent feedback history
└── workspace/               # Agent's sandboxed file workspace
```

---

## Example Session

```
SHAPE>  Write a function that checks if a string is a palindrome and test it.

[SHAPE] Thinking…

def is_palindrome(s: str) -> bool:
    s = s.lower().replace(" ", "")
    return s == s[::-1]

assert is_palindrome("racecar") == True
assert is_palindrome("hello")   == False
assert is_palindrome("A man a plan a canal Panama") == True
print("All tests passed.")

[Rate this response 1–5, or press Enter to skip] 5
[SHAPE] Thanks — feedback recorded.
```

---

## Deliverables

| File | Description |
|---|---|
| `data/docs/FN_Report_MichaelRivas_Group3_ITAI2376_14562.pdf` | Project report |
| `demo/output/FN_Demo_MichaelRivas_Group3_ITAI2376_14562_(FINAL).mp4` | Demo video |
| `docs/FN_Proposal_MichaelRivas_Group3_ITAI2376_14562.pdf` | Project proposal |

---

*SHAPE — built for ITAI2376, Group 3. Runs entirely offline on any machine.*
