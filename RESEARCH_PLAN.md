# Research & Execution Plan (`RESEARCH_PLAN.md`)

> **Track:** Person 1 — Data Engineering & Evaluation Lead  
> **Workspace:** `D:\neutron_star`  
> **Goal:** Deliver leak-free, schema-validated data pipelines and a deterministic, competition-faithful offline evaluation harness that enforces all Week 02 constraints.

---

## Phase 0 — Source Verification (Completed, Preliminary)
- Identify official public sources for FictionalQA, RepLiQA (`repliqa_0`), and The Elsewhere Atlas (`aayush-decoder/elsewhere-atlas`).
- Record evidence, access status, licensing notes, and blockers in [DATASET_SOURCE_REGISTER.md](DATASET_SOURCE_REGISTER.md).
- *Outcome:* Public URLs located; full local verification awaits resolution of open organizer questions.

## Phase 1 — Clean Project Foundation (Current Phase)
- Establish `D:\neutron_star` as the authoritative workspace (restarted cleanly from zero).
- Preserve `DATASET_SOURCE_REGISTER.md` unmodified.
- Create directory layout (`configs/`, `data/`, `src/`, `scripts/`, `tests/`, `experiments/`, `results/`, `models/`).
- Write governance docs: `README.md`, `CHECKS.md`, `requirements.txt`, `RESEARCH_PLAN.md`, `WEEK02_SPECIFICATION.md`, `DATASET_EXPLORATION_PLAN.md`, `DATA_SCHEMA.md`, `.gitignore`.
- Preserve Git repo and remote without committing or pushing.
- *Exit Criteria:* Directory tree, preserved hash, and doc completeness verified.

## Phase 2 — Environment & Organizer Clarification (Next Gate)
- Resolve `OQ-01` through `OQ-07` in [CHECKS.md](CHECKS.md) (especially FictionalQA split choice, RepLiQA `repliqa_1`–`repliqa_4` policy, Elsewhere Atlas license & `ANSWERS.md`).
- Set up an isolated Python virtual environment (`.venv/`) in `D:\neutron_star` once approved (Python is currently missing from `PATH`).
- Install approved packages from `requirements.txt` and record exact pinned versions (lockfile).
- Check HF access/revisions without downloading full corpora until approved.

## Phase 3 — Authorized Download & Dataset Exploration
- Download **only** approved splits at pinned HF commit hashes into `data/raw/` (validation/practice strictly into `data/eval/`).
- Execute [DATASET_EXPLORATION_PLAN.md](DATASET_EXPLORATION_PLAN.md):
  - Inspect Dataset A (FictionalQA) record structure, QA pairs, source IDs, duplicates.
  - Inspect Dataset B (`repliqa_0`) document fields, QA formatting, document/answer lengths.
  - Inspect Dataset C (`corpus` and `practice`) passage IDs, narrative fact patterns, `question_id` mapping, `UNKNOWN` answers.
- Update [DATA_SCHEMA.md](DATA_SCHEMA.md) from `PENDING` to `VERIFIED` using real observed samples and statistics.
- Save inspection reports under `results/`.

## Phase 4 — Evaluation Harness & Anti-Leakage Suite (Before Modeling)
- Implement deterministic scorer in `src/eval/` adhering to official Exact Match rules (plus per-category breakdowns such as Elsewhere Atlas's six question types).
- Implement budget checkers in `src/eval/` for ≤ 500M params, ≤ 600 MB artifact, and ≤ 1.75 GiB CPU RSS.
- Implement leakage checker in `src/data/` verifying zero exact/ID/near-duplicate overlap between `data/processed/` and `data/eval/`.
- Write comprehensive `pytest` unit tests in `tests/` (normalization edge cases, `UNKNOWN`, leakage fixtures, schema checks).

## Phase 5 — Training Data Preparation & Handoff
- Build reproducible, config-driven loaders & canonicalizers in `src/data/` writing **training-only** outputs to `data/processed/`.
- Produce tokenization length histograms and coverage reports to inform model context-length and curriculum decisions.
- Hand off versioned, audited datasets + frozen evaluator + baseline checks to modeling teammates.

## Phase 6 — Iterative Support & Final Audit
- Maintain frozen evaluation harness across all student experiments.
- Run final pre-submission compliance sweep against [CHECKS.md](CHECKS.md) (offline, CPU-only, closed-book, deterministic, RAM/size/param caps).

---

## Core Learning Track (Person 1)
1. **JSON and JSONL** — Record inspection & canonical output format.
2. **Pandas** — Profiling, null checks, grouping, duplicate detection.
3. **Hugging Face Datasets** — Reproducible loading, caching, pinned revisions.
4. **Tokenization** — Measuring real input/output token distributions.
5. **Data Leakage** — Protecting benchmark integrity across splits.
6. **Exact Match** — Deterministic scoring and normalization edge cases.
