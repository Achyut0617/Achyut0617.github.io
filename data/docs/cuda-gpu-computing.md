# cuda-gpu-computing
*CUDA and GPU computing: kernels, thread/block design and host-device transfers, plus the GPU codebases I study*
> This document was assembled automatically from the repository README. It is rewritten in full AETHER depth on the next sync with the LLM.

## 01 · Introduction
_Not covered in the README yet._

## 02 · Motivation
_Not covered in the README yet._

## 03 · First principles
_Not covered in the README yet._

## 04 · Mechanism
### CUDA & GPU Computing
GPU programming with CUDA: writing kernels, organising threads and blocks, moving
data between host and device, and measuring the speed-up over the CPU. This repo
holds the CUDA projects I build and the open-source GPU codebases I study.

Each project is a standalone folder, merged here with its full commit history.
### Projects
| Folder | Project | What it shows | Stack |
|---|---|---|---|
| [`cuda-signal-processing/`](cuda-signal-processing) | GPU moving-average filter over 500 signals × 10,000 samples (5 M samples) | One thread per sample, 256-thread blocks, one host→device and one device→host copy for the whole batch, CPU-checked output, host unit tests | CUDA C++, C++17, nvcc, Make |
| [`cuda-kernel-benchmarks/`](cuda-kernel-benchmarks) | Reduction, matrix multiply (fp32, fp16 tensor cores, INT8 `dp4a`) and softmax, multiple implementations with a CUB baseline for reduction | Warp shuffles, shared-memory tiling, register blocking, WMMA tensor cores, INT8 quantized matmul, online softmax, CPU-checked results | CUDA C++, C++17, nvcc, CUB, Make |
| [`cuda-scan-histogram/`](cuda-scan-histogram) | Prefix sum of 16M ints and a 256-bin histogram of 64M bytes | Hillis-Steele vs Blelloch vs warp-shuffle scan, multi-level scan of any length, atomic contention and shared-memory privatisation, CUB baselines | CUDA C++, C++17, nvcc, CUB, Make |
| [`cuda-image-convolution/`](cuda-image-convolution) | Gaussian blur of a 4096 × 4096 image | Global vs constant vs shared memory, halo tiles, separable filters | CUDA C++, C++17, nvcc, Make |
### How to review the kernels
Start with the [host tests](cuda-signal-processing/tests/test_host.cpp) and the [moving-average kernel](cuda-signal-processing/src/signal_processor.cu). Run the host checks with `make -C cuda-signal-processing test` using Make and a C++17 compiler. No GPU is required for that step.

For performance work, compare the [reduction variants](cuda-kernel-benchmarks/src/reduction.cu) and [matrix multiplication kernels](cuda-kernel-benchmarks/src/matmul.cu). The [benchmark table](cuda-kernel-benchmarks/README.md#results) is awaiting GPU measurements. Compile checks alone cannot establish a speedup.
### Open-source GPU codebases I study
Large open-source GPU projects I read, build and experiment with. They are other
people's work, included as git submodules in [`third_party/`](third_party): each
folder points to the original project at a pinned commit, and the authors' history
stays in their repos.

| Folder | Project | Licence |
|---|---|---|
| [`third_party/cuda-quantum`](https://github.com/NVIDIA/cuda-quantum) | [NVIDIA/cuda-quantum](https://github.com/NVIDIA/cuda-quantum) | Apache-2.0 |
| [`third_party/colibri`](https://github.com/JustVugg/colibri) | [JustVugg/colibri](https://github.com/JustVugg/colibri) | Apache-2.0 |

To download them as well:

```bash
git clone --recurse-submodules https://github.com/Achyut0617/cuda-gpu-computing.git
### or, in an existing clone
git submodule update --init third_party/colibri                 # small
git submodule update --init --depth 1 third_party/cuda-quantum  # large: shallow is enough
```

## 05 · Architecture
_Not covered in the README yet._

## 06 · Mathematics & key formulas
_Not covered in the README yet._

## 07 · Diagram
```mermaid
flowchart LR
  n0["cuda-image-convolution"]
  n1["cuda-kernel-benchmarks"]
  n2["cuda-scan-histogram"]
  n3["cuda-signal-processing"]
```
Top-level folders of the repository.

## 08 · Implementation
### Build a project
Requires an NVIDIA GPU, the CUDA Toolkit and a C++17 compiler. Every project
builds with `make` (`make ARCH=sm_75` / `sm_89` for other GPU generations) and
checks its GPU results against the CPU. CI compiles all of them for sm_75,
sm_86 and sm_89 on each push, and runs the host-side unit tests.

```bash
cd cuda-signal-processing
python3 tools/generate_signals.py   # creates data/input
make
make test                            # host unit tests, no GPU needed
./signal_processor data/input data/output 5
```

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
Next CUDA projects, one folder each:

- Matmul vs cuBLAS, profiled with Nsight Compute
- Streams and asynchronous copies to overlap transfer and compute
- Single-pass scan with decoupled look-back, and stream compaction
- A custom CUDA kernel called from PyTorch

## 14 · Quick reference
| Item | Value |
|---|---|
| Stack | Cuda, C++, Python, Makefile |
| Files | 40 |
| Commits | 41 |

Run:
```bash
git clone --recurse-submodules https://github.com/Achyut0617/cuda-gpu-computing.git
# or, in an existing clone:
git submodule update --init third_party/colibri                 # small
git submodule update --init --depth 1 third_party/cuda-quantum  # large: shallow is enough
```

## 15 · Checkpoint questions
_Generated with the full AETHER pass._
