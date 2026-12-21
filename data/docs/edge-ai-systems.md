# edge-ai-systems
*Edge AI semester projects: voice-controlled robot agent, Jetson Orin Nano rehab motion evaluator,…*
> This document was assembled automatically from the repository README. It is rewritten in full AETHER depth on the next sync with the LLM.

## 01 · Introduction
_Not covered in the README yet._

## 02 · Motivation
_Not covered in the README yet._

## 03 · First principles
_Not covered in the README yet._

## 04 · Mechanism
### Edge AI Systems
AI that runs where the data is: on a Jetson board, a local machine or a sensor
gateway, with no cloud round trip. All three were built as graded semester projects
in my B.Tech in Computer Science and Engineering (AI & Edge Computing). Each one also
has features I added myself, beyond what the semester brief asked for.

Each project is a standalone folder, merged here with its full commit history.

| Folder | Project | What runs at the edge | Stack |
|---|---|---|---|
| [`clawbot-agent/`](clawbot-agent) | **ClawBot**: local voice-controlled robotic agent | Offline speech recognition, LLM task planning through OpenClaw and Ollama, a safety policy with an approval gate, local task history, spoken feedback | Python, Vosk, Ollama, OpenClaw, pyttsx3, SQLite, Typer |
| [`rehab-motion-evaluator/`](rehab-motion-evaluator) | **Rehab Motion Evaluator**: real-time physiotherapy exercise monitor | Pose estimation, joint-angle scoring and rep counting on an NVIDIA Jetson Orin Nano | Python, MediaPipe, YOLOv8-Pose, TensorRT (FP16), Flask, SQLite |
| [`cold-storage-edge-ai/`](cold-storage-edge-ai) | **Cold Storage Edge AI**: spoilage-risk prediction | Classifies temperature, humidity and excursion time as Normal, Warning or High Risk, with a live dashboard | Python, scikit-learn, Streamlit, Plotly, MLflow |
### Where to start
- **Robotics** — Compare the [approval policy](clawbot-agent/src/clawbot/safety.py) with [its tests](clawbot-agent/tests/test_safety.py) to see which actions need confirmation.
- **Computer vision** — Start with the [joint-angle tests](rehab-motion-evaluator/tests/test_angles.py). The [Jetson deployment report](rehab-motion-evaluator/reports/Jetson%20edge%20AI%20rehab%20deployment.md) estimates 45–80 ms from camera to feedback. This is a calculated budget, pending an end-to-end measurement.
- **Sensor classification** — The [evaluation report](cold-storage-edge-ai/reports/evaluation_metrics.json) records 98.1% recall on 53 high-risk cases in a 1,200-row synthetic test set. Read the [data generator](cold-storage-edge-ai/src/generate_dataset.py) alongside the results to understand how the labels were assigned.
### Continuous integration
One workflow at the repo root ([`.github/workflows/ci.yml`](.github/workflows/ci.yml))
runs each project's lint and tests from its own folder, and only for the projects a
change touches.

| Project | Checks |
|---|---|
| `clawbot-agent` | `ruff check`, `pytest` |
| `rehab-motion-evaluator` | `ruff check`, `pytest` (no GPU needed) |
| `cold-storage-edge-ai` | `pytest` |

## 05 · Architecture
_Not covered in the README yet._

## 06 · Mathematics & key formulas
_Not covered in the README yet._

## 07 · Diagram
```mermaid
flowchart LR
  n0["clawbot-agent"]
  n1["cold-storage-edge-ai"]
  n2["rehab-motion-evaluator"]
```
Top-level folders of the repository.

## 08 · Implementation
### Run a project
```bash
cd rehab-motion-evaluator      # or clawbot-agent, cold-storage-edge-ai
```

Then follow that folder's README. Each keeps its own requirements, license,
changelog and docs.

> The rehab evaluator is a monitoring prototype, not a medical device. Its scores
> are computational indicators, not clinical assessments.

## 09 · Experiments & results
_Not covered in the README yet._

## 10 · Applications
_Not covered in the README yet._

## 11 · Comparisons
_Not covered in the README yet._

## 12 · Trade-offs & limitations
_Not covered in the README yet._

## 13 · Research & next steps
_Not covered in the README yet._

## 14 · Quick reference
| Item | Value |
|---|---|
| Stack | Python, HTML, JavaScript, CSS |
| Files | 162 |
| Commits | 70 |

Run:
```bash
cd rehab-motion-evaluator      # or clawbot-agent, cold-storage-edge-ai
```

## 15 · Checkpoint questions
_Generated with the full AETHER pass._
