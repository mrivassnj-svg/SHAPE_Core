# SHAPE_Core — Member Report Sections

**Project:** SHAPE — Self-Healing Autonomous Programming Engine
**Team:** Group 3, ITAI 2376-14562
**Scope:** Software only. The hardware tier described in earlier drafts
(Pi 5 host, Pi Zero 2 W terminal, Pico 2 sensor node, DHT22 and MQ-135
sensors) was dropped by team decision on December 3, 2026. No member
section below claims hardware work, because none is part of the
delivered project.

## Michael Rivas — Integration

Owns how the pieces fit together: the command-line interface, the
setup script, and the path a request takes from input, through the
agent loop, to a finished answer. Also responsible for the repository
itself — structure, documentation, and keeping the written claims in
line with the code that actually ships.

## Cherluk Sumdin — RL Feedback

Owns the feedback memory. Runs are rated after the fact; the ratings
are stored in feedback.jsonl, and once five or more exist they are
converted into hints that are added to later prompts. Current honest
status: two records on file, both rated 1, so the hint path is
implemented and tested but has not yet fired on live data.

## Olubukola "Olu" Kukoyi — Tools Integration

Owns the agent's four tools and the three-branch output parser that
decides, for every model response, whether it is a tool call, a final
answer, or a retry. The parser is what makes the custom ReAct loop
reliable enough to run without a framework.

## Taki Eddine Boubekri — Safety

Owns the InputGuard: the screening layer that checks requests before
the agent acts on them, and the guardrails around what the agent will
and will not attempt.

## Shared claims — corrected

Every member section uses the same facts, so the report cannot
disagree with itself:

- Agent loop: custom ReAct, plain Python. Not LangGraph.
- Model: CodeLlama 7B via Ollama. Not 13B.
- Sensors: none. The project is software only.
- Tests: 32 unit tests in three files (12 + 9 + 11); passing status
  to be confirmed by a recorded run before submission.
