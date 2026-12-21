# machine-learning-systems
*Machine learning systems: distributed training, federated learning and MLOps projects*
> This document was assembled automatically from the repository README. It is rewritten in full AETHER depth on the next sync with the LLM.

## 01 · Introduction
### What can be compared
The [model guide](pneumonia-detection-distributed-ml/README.md) lists the checkpoints, input shapes and an inference example. The Streamlit interface is currently disabled.

The models differ in architecture and input resolution. A difference in accuracy cannot be attributed to the parallelization strategy alone. A controlled comparison would hold the backbone, preprocessing, data split and training budget constant, then report accuracy, elapsed time and peak memory.

## 02 · Motivation
_Not covered in the README yet._

## 03 · First principles
_Not covered in the README yet._

## 04 · Mechanism
### Machine Learning Systems
Machine learning beyond a single notebook: how models are trained across devices,
how training is split between data, model and clients, and how models are tracked,
packaged and served (MLOps).

Each project is a standalone folder, merged here with its full commit history.

| Folder | Project | Focus | Stack |
|---|---|---|---|
| [`pneumonia-detection-distributed-ml/`](pneumonia-detection-distributed-ml) | Chest X-ray classification with three model implementations | Data parallelism · model parallelism · federated learning | Python, PyTorch, torchvision, scikit-learn |

## 05 · Architecture
### Layout
```
machine-learning-systems/
└── pneumonia-detection-distributed-ml/
    ├── modules/          # data-parallel, model-parallel and federated models
    ├── saved_models/     # trained weights (.pth)
    └── web/              # Streamlit front end (being reworked)
```

This is a research prototype for studying ML systems. It has no clinical validation.

## 06 · Mathematics & key formulas
_Not covered in the README yet._

## 07 · Diagram
```mermaid
flowchart LR
  n0["pneumonia-detection-distributed-ml"]
```
Top-level folders of the repository.

## 08 · Implementation
_Not covered in the README yet._

## 09 · Experiments & results
_Not covered in the README yet._

## 10 · Applications
_Not covered in the README yet._

## 11 · Comparisons
_Not covered in the README yet._

## 12 · Trade-offs & limitations
_Not covered in the README yet._

## 13 · Research & next steps
### Roadmap
Topics this repo will grow into, one project folder each:

- **Distributed training**: multi-GPU training with PyTorch DDP, and scaling studies
- **Federated learning**: client simulation, aggregation strategies, non-IID data
- **MLOps**: experiment tracking (MLflow), data and model versioning, CI for models
- **Serving**: packaging a model behind an API, containerising it, monitoring drift
- **Classical and applied ML**: comparing model families on real datasets

## 14 · Quick reference
| Item | Value |
|---|---|
| Stack | Python |
| Files | 14 |
| Commits | 7 |

Run:
```bash
machine-learning-systems/
└── pneumonia-detection-distributed-ml/
    ├── modules/          # data-parallel, model-parallel and federated models
    ├── saved_models/     # trained weights (.pth)
    └── web/              # Streamlit front end (being reworked)
```

## 15 · Checkpoint questions
_Generated with the full AETHER pass._
