# SHAPE Final Report — Corrected Passages

The 11-page report PDF (printed November 23) predates two events of
December 3, 2026: the fresh-clone code review, and the team's decision
to drop the hardware tier. Replace the passages below wherever they
appear, then re-export the PDF so the submitted copy matches the code.

## 1. Agent framework

Was: any passage crediting a "LangGraph ReAct loop."

Now: "SHAPE runs a custom ReAct loop written in plain Python. No agent
framework is used; the loop, including its three-branch output parser,
is the team's own code."

## 2. Model

Was: any passage naming "codellama:13b."

Now: "SHAPE is powered by CodeLlama 7B, served locally through Ollama,
as set in the project configuration."

## 3. Hardware and sensors

Was: any passage describing the Raspberry Pi 5 / Pi Zero 2 W / Pico 2
rig as delivered, or reporting live readings from DHT22 / MQ-135
sensors. (Earlier drafts also disagreed with each other — one
described live sensors, another a display-only node with no sensors.
Both versions are superseded by the passage below.)

Now: "SHAPE is a software-only project. An earlier design paired the
agent with a three-board hardware rig and environmental sensors; the
team dropped that tier on December 3, 2026, and the delivered system
is the agent software, its command-line interface, and its test
suite."

## 4. Feedback loop

Was: any passage presenting the reinforcement feedback as trained, or
as already improving live runs.

Now: "Rated runs are stored as feedback. Once five ratings exist,
they are distilled into prompt hints for later runs. At the time of
writing, two rated runs are on file, so the hint mechanism is
implemented and unit-tested but has not yet shaped a live run."

## 5. Deliverables list

Add: the proposal PDF listed in the README is still to be added to
the repository.
Remove: every hardware deliverable.
