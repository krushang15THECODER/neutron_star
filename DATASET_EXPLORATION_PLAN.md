# Dataset Exploration Plan (`DATASET_EXPLORATION_PLAN.md`)

> **Status:** Plan only — **do not execute downloads or run inspection scripts until approved.**  
> **Scope:** Datasets A (FictionalQA), B (RepLiQA `repliqa_0`), and C (The Elsewhere Atlas).  
> **Output Target:** Inspection summaries saved to `results/exploration_*.md` and verified schemas recorded back into [DATA_SCHEMA.md](DATA_SCHEMA.md).

---

## 0. Principles & Safety Rules
1. **Do not assume identical structures** across Datasets A, B, and C.
2. **Quarantine evaluation splits immediately:** Put `practice` / validation files under `data/eval/` and training files under `data/raw/`. Never inspect validation answers to hand-craft training rules or generate synthetic training examples.
3. **Record exact provenance:** Before saving stats, capture HF repo ID, commit hash (`revision`), config name, split name, file names, and download timestamp.
4. **Read-only inspection first:** Inspect headers, row counts, data types, nulls, sample rows, and distributions before writing any transformation or loader logic.

---

## 1. Dataset A — FictionalQA (First Dataset to Inspect)

**Prerequisite:** Resolve `OQ-01` (exact repo: `jwkirchenbauer/fictionalqa` vs. `jwkirchenbauer/fictionalqa_training_splits`, exact config & train/val split names).

**Inspection Checklist:**
- [ ] List all configs, splits, Parquet filenames, and row counts.
- [ ] Capture exact column names and Arrow/Pandas dtypes.
- [ ] Inspect 3–5 representative training records (redact/avoid logging val answers into shared notes if restricted).
- [ ] Check whether each record contains:
  - Question text and answer text (or multiple-choice options / labels)?
  - Document/context passages or standalone QA?
  - Source/event/document IDs usable for grouping splits without leakage?
- [ ] Check null/empty values, duplicate questions, duplicate documents, and encoding anomalies.
- [ ] Measure character, word, and token lengths (question, answer, and context if present).
- [ ] Verify exact separation between event/document groups in train vs. validation partitions.

---

## 2. Dataset B — RepLiQA (`repliqa_0` Training Split)

**Prerequisite:** Confirm `OQ-02` (policy on `repliqa_1`–`repliqa_4`). Download **only** `repliqa_0` until instructed otherwise.

**Inspection Checklist:**
- [ ] Confirm exact row count and full column list + dtypes in `repliqa_0`.
- [ ] Verify how many questions map to each `document_id` (is it uniformly 5 per doc, or variable?).
- [ ] Inspect how documents are stored (`document_extracted` vs. any other document/summary/metadata fields).
- [ ] Inspect how questions and answers are represented (including any unanswerable flags, `"The answer is not found..."` style strings, or long vs. short answer formats).
- [ ] Compute document length distribution (min, p50, p90, p95, p99, max) in characters, words, and tokens.
- [ ] Compute question and answer length distributions.
- [ ] Check nulls, duplicate `document_id` + `question` pairs, and whitespace/PDF-extraction artifacts.

---

## 3. Dataset C — The Elsewhere Atlas (`aayush-decoder/elsewhere-atlas`)

**Prerequisite:** Check HF dataset card YAML for license (`OQ-03`) and read `ANSWERS.md` before building scoring logic.

**Inspection Checklist — `corpus` (Training):**
- [ ] Verify exact row count (expected ~90,111 passages per HF card) and exact column names/dtypes (`id`, `text`, plus any extra columns).
- [ ] Inspect ID format: are IDs purely sequential, typed by entity/record category, or cross-referenced inside `text`?
- [ ] Sample passages across categories (maps, logs, institutional records, festival programs, recipes, etc.) to understand how entities, facts, dates (through 2035), and relationships are expressed.
- [ ] Check for structured metadata files or graph/table files in the HF repo besides `corpus` and `practice`.
- [ ] Check duplicate `id`s, duplicate `text`s, empty strings, and passage length distribution (chars, words, tokens).

**Inspection Checklist — `practice` (Quarantined Local Evaluation):**
- [ ] Store strictly under `data/eval/elsewhere_atlas_practice/`.
- [ ] Verify row count (expected 500) and exact columns/dtypes (`question_id`, `question`, `expected_answer`, `accepted_answers`, plus any extra metadata like category/type).
- [ ] Count `UNKNOWN` targets, list length distribution of `accepted_answers`, and check uniqueness of `question_id`.
- [ ] Run preliminary question-type distribution check against the documented mix (30/25/15/10/10/10) if category tags exist.
- [ ] **Never** copy `practice` rows into `data/processed/` or use them for training/teacher generation.

---

## 4. Cross-Dataset Audit
- [ ] Check exact and normalized overlap between all training splits and all evaluation/practice splits.
- [ ] Compare answer-style differences across Datasets A, B, and C (short entity spans vs. descriptive answers vs. `UNKNOWN`).
- [ ] Document findings and update [DATA_SCHEMA.md](DATA_SCHEMA.md) before writing Phase 4/5 loaders.

---

## 5. Planned Output Artifacts (in `results/`)
- `results/exploration_fictionalqa.md`
- `results/exploration_repliqa_0.md`
- `results/exploration_elsewhere_atlas.md`
- `results/token_length_summary.csv` (gitignored CSV; summarized in Markdown)
