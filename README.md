# Genesis 2.0 Neutron Star

> **Authoritative Project Workspace:** `D:\neutron_star`  
> Do **not** use or modify the legacy `D:\neutron-star-2026` directory.  
> **Lead (this track):** Person 1 — Data Engineering & Evaluation Lead  
> **Status:** Phase 1 — Clean project foundation established (no downloads, installs, training, or inference performed yet)

---

## 1. Mission & Scope

Genesis 2.0 Neutron Star is a constrained **Tiny LLM knowledge-retention and closed-book QA** project. Person 1 owns:

1. **Data Engineering:** Official dataset verification, provenance tracking, schema validation, deduplication, tokenization length auditing, and strict anti-leakage separation between training and evaluation sets.
2. **Evaluation:** Deterministic, reproducible, offline answer checking aligned with the competition's strict Exact Match / grading rules, plus RAM, artifact-size, and parameter-budget compliance checks.

---

## 2. Official Competition Constraints (Week 02 Baseline)

### Confirmed Rules (from Week 02 Brief)
- **Dataset A:** FictionalQA
- **Dataset B:** RepLiQA — using **`repliqa_0`** for new training
- **Dataset C:** The Elsewhere Atlas
- **Model Parameter Cap:** Maximum **500M learned parameters** per student model
- **Quantized Artifact Cap:** Maximum **600 MB** quantized model size
- **Inference Memory Cap:** Maximum **1.75 GiB** CPU inference RAM
- **Inference Regime:** **CPU-only**, **offline**, and **closed-book** for ranked inference (no retrieval, no network, no external context at test time)
- **Scoring:** Strict deterministic answer checking
- **Data Integrity Rule:** Validation data must **never** be used for training or teacher/synthetic data generation

### Pending Organizer Confirmation
See [WEEK02_SPECIFICATION.md](WEEK02_SPECIFICATION.md) and [CHECKS.md](CHECKS.md) for the full list of open questions (exact FictionalQA repo/config/split, RepLiQA `repliqa_1`–`repliqa_4` policy, Elsewhere Atlas license & `ANSWERS.md` normalization rules, hidden test protocol, quantization format, and RAM measurement method).

---

## 3. Repository Layout

```text
D:\neutron_star\
├── README.md                     # Project overview and quick orientation
├── WEEK02_SPECIFICATION.md       # Authoritative rules vs. pending organizer questions
├── RESEARCH_PLAN.md              # Phased engineering & evaluation roadmap
├── CHECKS.md                     # Hard compliance gates and release checklist
├── DATASET_SOURCE_REGISTER.md    # Verified dataset sources & blockers (preserved from Day 1)
├── DATASET_EXPLORATION_PLAN.md   # Read-only inspection protocol once downloads are approved
├── DATA_SCHEMA.md                # Known vs. unverified schemas & planned canonical contract
├── requirements.txt              # Planned Python dependencies (not installed yet)
├── .gitignore                    # Excludes raw data, model weights, secrets, caches
├── configs/                      # Experiment, data-split, and evaluation YAML/JSON configs
├── data/
│   ├── raw/                      # Unmodified official downloads (gitignored)
│   ├── interim/                  # Cleaned/normalized staging tables (gitignored)
│   ├── processed/                # Approved training corpora only (gitignored)
│   └── eval/                     # Quarantined validation/practice sets (gitignored)
├── src/
│   ├── data/                     # Future dataset loaders, validators, leakage checkers
│   ├── eval/                     # Future deterministic scorer & budget verifiers
│   └── utils/                    # Shared config, hashing, and logging helpers
├── scripts/                      # Future CLI entrypoints (inspection, audit, eval)
├── tests/                        # Unit tests for schemas, anti-leakage, and scoring
├── experiments/                  # Experiment definitions, manifests, and run metadata
├── results/                      # Evaluation summaries, audit reports, metric tables
└── models/                       # Local checkpoints & quantized artifacts (gitignored)
```

---

## 4. Document Guide

1. [DATASET_SOURCE_REGISTER.md](DATASET_SOURCE_REGISTER.md) — Official source URLs, licenses, gating status, and verification evidence (preserved unmodified).
2. [WEEK02_SPECIFICATION.md](WEEK02_SPECIFICATION.md) — Competition rules, hardware/runtime limits, and pending organizer questions.
3. [CHECKS.md](CHECKS.md) — Mandatory pre-download, pre-train, leakage, and submission verification gates.
4. [RESEARCH_PLAN.md](RESEARCH_PLAN.md) — Phased execution plan (Foundation → Inspection → Baseline Eval → Data Pipeline → Iteration).
5. [DATASET_EXPLORATION_PLAN.md](DATASET_EXPLORATION_PLAN.md) — Structured exploration checklist for Datasets A, B, and C.
6. [DATA_SCHEMA.md](DATA_SCHEMA.md) — Verified card-level fields, unverified fields (`PENDING`), and canonical record design.
7. [docs/DATA_INGESTION.md](docs/DATA_INGESTION.md) — Reusable, schema-agnostic dataset ingestion framework (`src/data/`) usage and limitations.

---

## 5. Current Phase 1 Status

- [x] Authoritative workspace established at `D:\neutron_star`
- [x] Existing `DATASET_SOURCE_REGISTER.md` preserved untouched
- [x] Directory skeleton and core governance docs created
- [x] Existing Git repo and `origin` remote preserved (no commits/pushes made)
- [ ] **Environment setup pending:** Python was not detected on `PATH` during Phase 1 check; packages in `requirements.txt` are **not** installed yet
- [ ] **Dataset downloads paused:** Awaiting resolution of open source/split questions and explicit approval
