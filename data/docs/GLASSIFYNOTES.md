# GLASSIFYNOTES
*Transperent note taking app !!!*
> This document was assembled automatically from the repository README. It is rewritten in full AETHER depth on the next sync with the LLM.

## 01 · Introduction
_Not covered in the README yet._

## 02 · Motivation
_Not covered in the README yet._

## 03 · First principles
_Not covered in the README yet._

## 04 · Mechanism
### GlassifyNotes
A small, always-on-top desktop editor for taking notes while reading or watching a lecture. The window fades to 30% opacity when the pointer leaves the editor and returns to 75% when you move back over it.
### Try it
Type a note, paste an image and press **Ctrl+Shift+S**. Choose a filename ending in `.docx` for Word or `.html` for a browser. Open the saved file to check the result.

| Shortcut | Action |
|---|---|
| Ctrl+V | Paste clipboard content |
| Ctrl+S | Save |
| Ctrl+Shift+S | Save as |
| Ctrl+Q | Save and exit |

The [desktop application](main.py) uses PyQt5 for the editor and python-docx for Word export.

## 05 · Architecture
_Not covered in the README yet._

## 06 · Mathematics & key formulas
_Not covered in the README yet._

## 07 · Diagram
_No diagram yet._

## 08 · Implementation
### Run locally
From the repository root, create a Python environment in PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install PyQt5 python-docx beautifulsoup4 Pillow
.\.venv\Scripts\python.exe main.py
```

On macOS or Linux, replace `.\.venv\Scripts\python.exe` with `./.venv/bin/python`.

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
| Stack | Python |
| Files | 5 |
| Commits | 4 |

Run:
```bash
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install PyQt5 python-docx beautifulsoup4 Pillow
.\.venv\Scripts\python.exe main.py
```

## 15 · Checkpoint questions
_Generated with the full AETHER pass._
