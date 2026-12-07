# SHAPE_Core — Handoff Status

**Project:** SHAPE — Self-Healing Autonomous Programming Engine
**Team:** Group 3, ITAI 2376-14562
**Due:** December 6, 2026, 11:59 PM
**Scope:** Software only. The three-tier hardware rig (Raspberry Pi 5 host,
Pi Zero 2 W field terminal, Pico 2 sensor node) was dropped by team
decision on December 3, 2026. No hardware is part of this project, and
no hardware code ships in this repository.

## What SHAPE is

SHAPE is a self-healing programming engine: a local AI agent that takes
a programming task, works on it with a set of tools, checks its own
output, and uses ratings from past runs to steer future ones.

## How it works

- **Agent loop:** a custom ReAct loop written in plain Python. SHAPE
  does not use LangGraph or any other agent framework.
- **Output parser:** a three-branch parser that sorts each model
  response into a tool call, a final answer, or a retry.
- **Tools:** four tools the agent can call while working on a task.
- **Safety:** an InputGuard screens incoming requests before the agent
  acts on them.
- **Feedback memory:** a reinforcement-style feedback loop. Runs are
  rated, and once enough ratings exist (five or more), the ratings are
  turned into hints that are added to later prompts. These are prompt
  hints learned from ratings — the model itself is not retrained.
- **Model:** CodeLlama 7B, run locally through Ollama. (Earlier drafts
  said codellama:13b. That was wrong; the configuration points at the
  7B model.)

## Interfaces

- Command-line interface for running the agent.
- A setup script that prepares a fresh machine.
- A demo video is included in the repository.

## Tests

32 unit tests ship with the project, in three files (12 + 9 + 11).
Status: written and counted. They have not been run in the final
evaluation pass, so treat "passing" as unconfirmed until someone runs
the suite and records the result here.

Test run result: ______ (fill in before submission)

## Feedback data — honest status

feedback.jsonl currently holds 2 records, both rated 1. Because hints
only activate at five records, the feedback loop has not yet influenced
a run. The mechanism is implemented and tested; the live evidence is
still to be collected.

## Known gaps before submission

- Run the full test suite and record the result above.
- Collect at least five rated runs so the feedback hints activate, or
  leave the honest status note as written.

Closed Dec 6, 2026: the committed editor swap file was removed; the demo guide's notebook names now match the real filenames; the README no longer lists a proposal PDF (none exists in the repo); the submission date is December 6, 2026, 11:59 PM, and the corrected report source states it.
