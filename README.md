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

## Architecture

```
User Input
    │
    ▼
┌─────────────┐
│  InputGuard │  ← Safety screening (blocked patterns, out-of-scope)
└──────┬──────┘
       │
       ▼
┌──────────────────────────────────────────────────────┐
│  ReAct Agent (custom loop + Ollama / CodeLlama 7B)   │
│                                                       │
│  Thought → Action → Observation → … → Final Answer   │
│                                                       │
│  Tools available:                                     │
│    • code_executor  (run Python in sandbox)           │
│    • linter         (pyflakes static analysis)        │
│    • file_manager   (read/write workspace files)      │
│    • doc_search     (offline FAISS doc index)         │
└──────┬───────────────────────────────────────────────┘
       │
       ▼
┌──────────────┐
│   Output     │  ← Returned to CLI
└──────┬───────┘
       │
       ▼
┌──────────────────┐
│  FeedbackMemory  │  ← User rates 1–5 → rolling avg → policy hint
│  (feedback loop) │    next run() injects hint into prompt
└──────────────────┘
```

---

## Setup

### Option A — Google Colab (no install)

Open any notebook in `notebooks/` directly in Colab. The first cell clones the repo and installs dependencies automatically.

### Option B — Local (fully offline after setup)

Run `setup.sh` **once** while connected to the internet. After that, the internet can be disconnected permanently — SHAPE runs entirely from local disk.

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
# or with verbose reasoning:
python main.py --verbose
```

> **How offline mode is enforced:** `doc_search.py` sets `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1` at import time, preventing any Hugging Face network call. The embedding model is loaded from `~/.cache/shape_embeddings/`. Ollama only communicates with `localhost:11434`.

---

## Configuration (`config.yaml`)

| Key | Default | Description |
|---|---|---|
| `model` | `codellama` | Ollama model name |
| `ollama_url` | `http://localhost:11434` | Ollama API base URL |
| `temperature` | `0.2` | LLM temperature (lower = more deterministic) |
| `context_window` | `4096` | Token context window |
| `memory_window` | `6` | Conversation turns kept in memory |
| `max_iterations` | `8` | Max ReAct loop iterations |
| `executor_timeout` | `10` | Code execution timeout (seconds) |
| `feedback_path` | `data/feedback.jsonl` | Feedback history file |
| `workspace_dir` | `workspace` | Sandboxed file workspace |
| `doc_index_path` | `data/doc_index` | FAISS index directory |
| `docs_dir` | `data/docs` | Source docs for index building |

---

## Project Structure

```
SHAPE_Core/
├── main.py                  # CLI entry point
├── config.yaml              # Runtime configuration
├── requirements.txt
├── shape/
│   ├── __init__.py
│   ├── agent.py             # Core ReAct agent (custom ReAct loop)
│   ├── parser.py            # parse_llm_output() — ReAct output parser
│   ├── memory.py            # Sliding-window conversation memory
│   ├── prompts.py           # REACT_SYSTEM prompt template
│   ├── rewards.py           # FeedbackMemory — prompt-conditioning feedback loop
│   ├── feedback.py          # Compatibility shim → rewards.py
│   ├── safety.py            # Input guard / safety screening
│   └── tools/
│       ├── __init__.py
│       ├── code_executor.py # Sandboxed Python execution
│       ├── linter.py        # pyflakes static analysis
│       ├── file_manager.py  # Workspace file I/O
│       └── doc_search.py    # Offline FAISS doc search
├── notebooks/               # Four Jupyter notebooks (run in Colab or locally)
├── tests/                   # Unit tests (pytest)
├── data/
│   ├── docs/                # Place .md doc files here
│   ├── doc_index/           # Auto-generated FAISS index
│   └── feedback.jsonl       # Feedback history
└── workspace/               # Agent's sandboxed file workspace
```

---

## Example Session

```
SHAPE>  Write a function that checks if a string is a palindrome and test it.

[SHAPE] Thinking…

Here is the function:

    def is_palindrome(s: str) -> bool:
        s = s.lower().replace(" ", "")
        return s == s[::-1]

    # Tests
    assert is_palindrome("racecar") == True
    assert is_palindrome("hello")   == False
    assert is_palindrome("A man a plan a canal Panama") == True
    print("All tests passed.")

[Rate this response 1–5, or press Enter to skip] 5
[SHAPE] Thanks — feedback recorded.
```
---
collect_feedback() records {input, output, score} and get_policy_hint() goes into the system prompt.
---
CodeLlama rejects Ollama's native tool-calling, so dispatch is done by parse_llm_output().
---
(self-healing): today healing happens only if the model chooses to run code_executor and then chooses to fix what it sees. Nothing enforces it, yet
---
## Deliverables

| File | Description |
|---|---|
| `FN_Report_MichaelRivas_Group3_ITAI2376_14562.pdf` | Project report |
| `FN_Demo_MichaelRivas_Group3_ITAI2376_14562.mp4` | Demo video |
| `FN_Proposal_MichaelRivas_Group3_ITAI2376_14562.pdf` | Project proposal |

---

*SHAPE — built for ITAI2376, Group 3. Runs entirely offline on any machine.*
