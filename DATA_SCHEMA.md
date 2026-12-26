# Data Schema Registry (`DATA_SCHEMA.md`)

> **Status:** Preliminary — **no datasets have been downloaded or locally inspected yet.**  
> **Rule:** Never invent fields. Every entry below is explicitly tagged as:
> - `CARD-DOC`: Cited in publicly indexed Hugging Face dataset card metadata (still to be verified on actual Parquet/Arrow files after authorized download).
> - `PENDING`: Not yet verified; must be populated during Phase 3 inspection.

---

## 1. Raw Dataset Schemas (Distinct — Do Not Assume Uniformity)

### 1.1 Dataset A — FictionalQA
- **Official Repos (choice pending `OQ-01`):** `jwkirchenbauer/fictionalqa`, `jwkirchenbauer/fictionalqa_training_splits`
- **Format (`CARD-DOC`):** Parquet (`.parquet`) shards
- **Columns / Types:** `PENDING` (do not assume column names until exact repo/config/split is confirmed and inspected)
- **Source / Group ID Field:** `PENDING`
- **Split Mapping:** `PENDING` (`OQ-01`)

### 1.2 Dataset B — RepLiQA (`ServiceNow/repliqa`, split `repliqa_0`)
- **Format:** Hugging Face dataset (`datasets.load_dataset("ServiceNow/repliqa", split="repliqa_0")`)
- **Partial Fields (`CARD-DOC`):**

| Field Name | Documented Description | Exact Arrow Dtype | Verification |
| :--- | :--- | :--- | :--- |
| `document_id` | Unique identifier for source reference document (multiple questions share one document) | `PENDING` | `CARD-DOC` |
| `document_extracted` | Text extracted from the source PDF reference document | `PENDING` | `CARD-DOC` |
| `question` | Natural-language question about the document | `PENDING` | `CARD-DOC` |
| `answer` | Ground-truth answer derived from the document | `PENDING` | `CARD-DOC` |
| *(additional columns)* | Full column list (e.g., topic/metadata/long-answer/unanswerable flags if present) | `PENDING` | `PENDING` |

### 1.3 Dataset C — The Elsewhere Atlas (`aayush-decoder/elsewhere-atlas`)

#### Configuration: `corpus` (Training — 90,111 English passages per HF card)
| Field Name | Documented Description | Exact Arrow Dtype | Verification |
| :--- | :--- | :--- | :--- |
| `id` | Unique passage tracking identifier | `PENDING` | `CARD-DOC` |
| `text` | Natural-language passage containing world lore/facts through 2035 | `PENDING` | `CARD-DOC` |
| *(additional columns/files)* | Confirm whether separate entity/relation tables exist | `PENDING` | `PENDING` |

#### Configuration: `practice` (Quarantined Local Evaluation — 500 questions per HF card)
| Field Name | Documented Description | Exact Arrow Dtype | Verification |
| :--- | :--- | :--- | :--- |
| `question_id` | Unique evaluation query identifier (used to join predictions after inference) | `PENDING` | `CARD-DOC` |
| `question` | Model input prompt (only field fed to the model at inference) | `PENDING` | `CARD-DOC` |
| `expected_answer` | Gold-standard reference answer (`UNKNOWN` for missing attributes) | `PENDING` | `CARD-DOC` |
| `accepted_answers` | Alternative valid answer strings | `PENDING` | `CARD-DOC` |
| *(additional columns)* | Confirm whether category/hop/premise metadata exists | `PENDING` | `PENDING` |

---

## 2. Proposed Canonical Evaluation & Provenance Contract (Draft — Not Implemented)

To prevent accidental data mixing and enforce deterministic offline evaluation, downstream code **may** adopt these minimal internal JSONL contracts once raw schemas are verified:

- **Training Corpus Record (`data/processed/`, draft):**
  `source_dataset`, `source_revision`, `source_split`, `source_id`, `record_type` (`passage` | `qa`), `text` / `question` / `answer` (exact final fields to be finalized after Phase 3 inspection).
- **Evaluation Record (`data/eval/`, draft — never mixed into training):**
  `dataset`, `split`, `question_id`, `question`, `expected_answer`, `accepted_answers`.
- **Prediction Record (`results/`, draft):**
  `question_id`, `prediction`, `raw_output`, `latency_ms` (joined to evaluation labels **only** inside the scorer after inference completes).

> Status: **Draft design only.** Do not finalize schema validators until Phase 3 inspection confirms real raw columns, dtypes, and `ANSWERS.md`.
