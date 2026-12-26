# Compliance & Verification Checks (`CHECKS.md`)

> Purpose: Mandatory pass/fail gates for Genesis 2.0 Neutron Star (`D:\neutron_star`).  
> Every gate must record actual measured evidence — never mark a check `[x]` based on assumption.

---

## 1. Phase 1 Foundation & Environment Verification

- [x] Authoritative workspace is `D:\neutron_star` (legacy `D:\neutron-star-2026` untouched/unused)
- [x] `DATASET_SOURCE_REGISTER.md` preserved with matching SHA-256 hash (`23EB4CDFB4723758A02180E6C7D5568AD0EDA31B6DBFDEC66DE87D94E8F8B5E9`)
- [x] Core directories created (`configs/`, `data/{raw,interim,processed,eval}/`, `docs/organizer/`, `src/{data,eval,utils}/`, `scripts/`, `tests/`, `experiments/`, `results/`, `models/`)
- [x] Core docs created (`README.md`, `CHECKS.md`, `requirements.txt`, `RESEARCH_PLAN.md`, `WEEK02_SPECIFICATION.md`, `DATASET_EXPLORATION_PLAN.md`, `DATA_SCHEMA.md`, `.gitignore`)
- [x] Official Week 02 PDF archived at `docs/organizer/Tiny LLM - Week 2.pdf` (original retained at workspace root; both 121,050 bytes, SHA-256 `7150B0DB518DE391C16A2154136368B943832CA713A3DC20751F761E8072C76E`, `COPY_MATCH=True`)
- [x] Existing Git repository and `origin` remote preserved unchanged (`https://github.com/krushang15THECODER/neutron_star.git`)
- [x] No datasets downloaded, no models downloaded, no packages installed, no training/inference run, no Git commit/push

### Python 3.12.10 Virtual Environment Verification (Verified 2026-12-26)
| Check | Actual Measured Result | Status |
| :--- | :--- | :--- |
| Interpreter path | `D:\neutron_star\.venv\Scripts\python.exe` | `PASS` |
| Python version | `Python 3.12.10` | `PASS` |
| `sys.prefix` | `D:\neutron_star\.venv` | `PASS` |
| `sys.base_prefix` | `C:\Users\NEET\AppData\Local\Python\pythoncore-3.12-64` | `PASS` |
| Isolated venv (`prefix != base_prefix`) | `True` | `PASS` |
| `pip` version | `pip 25.0.1` (`D:\neutron_star\.venv\Lib\site-packages\pip`) | `PASS` |
| Installed packages (`pip list`) | `pip 25.0.1` only (no project packages installed yet) | `PASS` |

---

## 2. Dataset Provenance & Licensing Gates (Before Any Download)

- [x] **Gate D1 (Repo Links) — Official PDF Links Verified:** Embedded `/URI` hyperlinks in `Tiny LLM - Week 2.pdf` confirm:
  - Dataset A: FictionalQA — `https://huggingface.co/datasets/jwkirchenbauer/fictionalqa`
  - Dataset B: RepLiQA — `https://huggingface.co/datasets/ServiceNow/repliqa` (`repliqa_0` for training going forward)
  - Dataset C: The Elsewhere Atlas — `https://huggingface.co/datasets/aayush-decoder/elsewhere-atlas`
- [ ] **Gate D1b — FictionalQA Exact Config/Split Selection:** Exact internal config/split/shard inside `jwkirchenbauer/fictionalqa` for training vs. validation is **PENDING** (not specified in PDF)
- [ ] **Gate D2 — Revision Pinning:** Exact Hugging Face commit hashes recorded in config and `DATASET_SOURCE_REGISTER.md` (deferred until authorized download/metadata check)
- [ ] **Gate D3 — License Audit:**
  - FictionalQA: MIT (public card confirmed; verify on target revision)
  - RepLiQA: CC-BY-4.0 (public card confirmed; verify on target revision)
  - The Elsewhere Atlas: **PENDING** — license string not stated in Week 02 PDF; verify exact license field in HF dataset card YAML before download/redistribution
- [ ] **Gate D4 — No Unofficial/Outside Training Data:** No unofficial QA datasets, private APIs, or outside training data mixed into raw/processed data; PDF example QA pairs (pages 6–7) must **not** be used as training QA pairs
- [ ] **Gate D5 — Independent Student Isolation:** All three students must start from approved original checkpoints and learn only their own corpus (no cross-student dataset-trained weights, adapters, or training examples)

---

## 3. Data Integrity & Anti-Leakage Gates (After Authorized Download)

- [ ] **Gate L1 — Physical Quarantine:** Validation/practice files live strictly under `data/eval/` and are **never** used for training, model adaptation, or teacher/synthetic data generation
- [ ] **Gate L2 — Exact & Near-Duplicate Check:** No overlap between held-out evaluation questions/answers and `data/processed/` across normalized strings, IDs, and near-duplicate checks (note: PDF p. 2 clarifies supporting **facts** should stay in the training corpus, while held-out **questions and answers** must stay out of training)
- [ ] **Gate L3 — Split Purity:**
  - `ServiceNow/repliqa`: use **`repliqa_0`** only for new training going forward (do not train on other RepLiQA splits; document any prior split usage if applicable)
  - `aayush-decoder/elsewhere-atlas`: `corpus` only for training; validation/practice strictly reserved for local evaluation (feed **only** `question` to the model)
  - `jwkirchenbauer/fictionalqa`: exact train vs. validation split pending (`OQ-01`)
  - Verify genuinely `UNKNOWN` evaluation items are truly absent from the permitted corpus
- [ ] **Gate L4 — Schema, Source ID & Token Length Audit:** Null rates, malformed UTF-8, empty strings, traceable source IDs for derived examples, answer lengths, and tokenized document length distributions recorded in `results/`

---

## 4. Model & Runtime Compliance Gates (Confirmed by Official Week 02 PDF)

| Gate | Official Week 02 Requirement | Measurement Method | Status |
| :--- | :--- | :--- | :--- |
| **M1 — Parameter Count** | **≤ 500 million** learned parameters per deployed student, **including unmerged adapters** | Exact parameter count of deployed student + any unmerged adapters | `PENDING` |
| **M2 — Quantized Storage** | **≤ 600 MB (600,000,000 bytes)** per quantized **GGUF or ONNX** model; **separate adapters excluded; merged adapters count** | Exact on-disk byte size of actual model files (not ZIP archives) | `PENDING` |
| **M3 — CPU Inference RAM** | **≤ 1.75 GiB (1,792 MiB)** peak RAM per student, **including adapters, cache, and runtime**; load one student at a time | Peak RAM measured from loading through generation, excluding OS and frontend | `PENDING` |
| **M4 — Offline Execution** | 100% offline ranked inference | Run with network disabled; verify zero outbound requests | `PENDING` |
| **M5 — CPU-Only Execution** | CPU-only organizer-controlled runtime (4 CPU threads) | Force CPU device; verify no GPU/accelerator calls | `PENDING` |
| **M6 — Closed-Book Inference** | No retrieval, source documents, teacher, tools, answer lookup, or external facts | Verify inference loads only student model + tokenizer + single `question` (no conversation history) | `PENDING` |
| **M7 — Inference Limits** | **1,024-token context**, **greedy decoding**, **up to 64 generated tokens**, **30 seconds per question** | Harness assertion + per-question latency log | `PENDING` |

> **Training Budget Update (PDF pp. 1 & 4):** There are **no** training-token limits, **no** GPU training-time limits, and **no** teacher-generated token limits for any student or teacher model. Week 02 rules supersede any conflicting parent-brief figures.

---

## 5. Evaluation Determinism Gates

- [ ] **Gate E1 — Deterministic Decoding:** Greedy decoding, single question at a time, no conversation history; consecutive runs produce byte-identical outputs
- [ ] **Gate E2 — Deterministic Answer Checking (PDF p. 5):**
  - Reward matrix: answerable correct = `+1`, answerable `UNKNOWN` = `0`, answerable wrong/blank/missing/invalid = `-0.125`; genuinely `UNKNOWN` → `UNKNOWN` = `+1`, any other output = `-0.125`
  - No fuzzy matching, LLM judge, partial credit, or matched-control requirement
  - Normalization: case-insensitive, ignore extra whitespace and final `. ! ?`, normalize typographic apostrophes; accent-free variants & accepted aliases listed where available; equivalent numeric forms & supported unit conversions (e.g., `1000 W = 1 kW`); signs, years, and meaningful identifiers must match
  - Exact checker code & full unit-conversion table remain **PENDING**
- [ ] **Gate E3 — Unit Tests Pass:** `pytest` suite covers reward matrix, `UNKNOWN` abstention vs. wrong/blank penalties, normalization edge cases, leakage detector fixtures, and schema validation
- [ ] **Gate E4 — Reproducible Reports:** Every run saves config snapshot, dataset revision hashes, model/teacher checkpoints, predictions keyed by question ID, training/resource log (recommended: student/teacher tokens, hardware, elapsed time, failed runs), overall accuracy, and failure cases into `results/`

---

## 6. Organizer Questions Tracking (`OQ-01` – `OQ-08`)

| ID | Question | Resolution from Official Week 02 PDF | Status |
| :--- | :--- | :--- | :--- |
| **OQ-01** | FictionalQA exact HF repo, config, and train/val split names? | PDF p. 2 embedded link **confirms repo** `https://huggingface.co/datasets/jwkirchenbauer/fictionalqa`. **Exact internal config/split/shard names** are NOT stated in the PDF. | `PENDING` *(repo confirmed; config/split pending)* |
| **OQ-02** | RepLiQA `repliqa_1`–`repliqa_4` policy? | PDF p. 2 **resolves training rule**: use `repliqa_0` going forward; **do not train** on other RepLiQA splits going forward (prior runs may be kept if documented). Whether `repliqa_1`–`repliqa_4` may be used for local evaluation (vs. reserved as hidden eval) is not explicitly stated. | `PENDING` *(training rule resolved; eval-split status pending)* |
| **OQ-03** | Elsewhere Atlas exact license string and `ANSWERS.md`? | PDF pp. 2–3 confirm `aayush-decoder/elsewhere-atlas` and that *"Validation files will be communicated by the organizers."* License string and `ANSWERS.md` are **not** in the PDF. | `PENDING` |
| **OQ-04** | Deterministic scoring & normalization rules? | PDF p. 5 **confirms** reward matrix (`+1`/`0`/`-0.125`), `UNKNOWN`-only abstention, no fuzzy/LLM judge/partial credit, and core normalization rules. Exhaustive unit-conversion list, exact checker implementation, and internal punctuation/article rules remain unstated. | `PARTIALLY RESOLVED` *(core rules confirmed; exact checker details pending)* |
| **OQ-05** | Precise accounting for 500M params, 600 MB, and 1.75 GiB RAM? | PDF p. 1 **confirms**: ≤500M learned params (incl. unmerged adapters); ≤600 MB (**600,000,000 bytes**) quantized GGUF/ONNX (separate adapters excluded, merged count, actual model files not ZIP); ≤1.75 GiB (**1,792 MiB**) peak RAM (incl. adapters/cache/runtime, load→gen, excl. OS/frontend, one student at a time). Minor edge notes (tied embeddings, tokenizer file inclusion) unstated. | `RESOLVED` |
| **OQ-06** | Ranked inference interface, threads, context, max tokens, timeout? | PDF p. 5 **confirms**: offline CPU, 1 question at a time, no history, **4 CPU threads**, **1,024-token context**, **greedy decoding**, **up to 64 generated tokens**, **30 s/question**. Prompt template, reference machine specs, and final compatibility instructions *"will be communicated."* | `PARTIALLY RESOLVED` *(runtime settings confirmed; prompt/machine specs pending)* |
| **OQ-07** | Teacher / synthetic data policy? | PDF p. 4 **confirms**: any teacher model allowed (no teacher param cap, no token/GPU-time cap, no limit on teacher-generated tokens); declare teacher checkpoints/methods; use permitted corpus data only; verify generated facts; never use teacher at ranked inference; **private APIs and outside training data prohibited**; validation never used for teacher generation (p. 2). | `RESOLVED` |
| **OQ-08** | Local archival copy of official Week 02 PDF? | Archived `Tiny LLM - Week 2.pdf` into `docs/organizer/Tiny LLM - Week 2.pdf` (SHA-256 verified match; original preserved at root). | `RESOLVED` |
