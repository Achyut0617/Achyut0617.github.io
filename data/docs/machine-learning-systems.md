# machine-learning-systems
*Machine learning systems: distributed training, federated learning and MLOps projects*
> This document was assembled automatically from the repository README. It is rewritten in full AETHER depth on the next sync with the LLM.

## 01 · Introduction
_Not covered in the README yet._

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

| Folder | Project | Focus | Stack | Original repo |
|---|---|---|---|---|
| [`pneumonia-detection-distributed-ml/`](pneumonia-detection-distributed-ml) | Chest X-ray pneumonia classifier trained three ways and compared | Data parallelism · model parallelism · federated learning | Python, PyTorch, torchvision, scikit-learn | [PneumoniaDetection-DistributedML](https://github.com/Achyut0617/PneumoniaDetection-DistributedML) |

## 05 · Architecture
### Layout
```
machine-learning-systems/
└── pneumonia-detection-distributed-ml/
    ├── modules/          # data-parallel, model-parallel and federated models
    ├── saved_models/     # trained weights (.pth)
    └── web/              # Streamlit front end (being reworked)
```

Each project folder has its own README with setup and run steps.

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
| Commits | 6 |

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
