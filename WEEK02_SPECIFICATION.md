# Week 02 Specification (`WEEK02_SPECIFICATION.md`)

> **Authoritative Workspace:** `D:\neutron_star`  
> **Primary Source:** Official PDF archived at [docs/organizer/Tiny LLM - Week 2.pdf](docs/organizer/Tiny%20LLM%20-%20Week%202.pdf) (121,050 bytes, 8 pages, SHA-256 `7150B0DB518DE391C16A2154136368B943832CA713A3DC20751F761E8072C76E`; original copy preserved at `D:\neutron_star\Tiny LLM - Week 2.pdf`).  
> **Supplement:** Public HF metadata previously recorded in [DATASET_SOURCE_REGISTER.md](DATASET_SOURCE_REGISTER.md) (kept distinct from PDF statements).  
> **Precedence Rule (PDF p. 1):** *"Week 2 training-budget and deployment rules supersede any conflicting figures in the parent brief."*

---

## 1. Objective & Milestone Scope (PDF p. 1)
- Train **three independent student models**, one for each official dataset.
- Establish an initial trained checkpoint for every released dataset and complete **at least one fair comparison of two training approaches** (carefully explained negative results are valuable).
- No minimum accuracy target and no compulsory frontend for Week 02. Early export tests are encouraged; full compression and the offline application follow later.

---

## 2. Confirmed Competition Rules (Directly from Official PDF)

### 2.1 Official Datasets (PDF pp. 2–3, including embedded `/URI` links)
| Slot | Dataset | Official Link (PDF embedded URI) | PDF Instructions |
| :--- | :--- | :--- | :--- |
| **Dataset A** | FictionalQA | https://huggingface.co/datasets/jwkirchenbauer/fictionalqa | Use the approved FictionalQA corpus. Study repeated facts, writing styles, and question variations. Preserve source identifiers. |
| **Dataset B** | RepLiQA | https://huggingface.co/datasets/ServiceNow/repliqa | Use **`repliqa_0`** for training from now on. Do **not** train on other RepLiQA splits going forward. Teams that already trained on other RepLiQA splits may keep that work (no restart/penalty) and must document prior split usage. |
| **Dataset C** | The Elsewhere Atlas | https://huggingface.co/datasets/aayush-decoder/elsewhere-atlas | Explore the fictional world (archivist records through 2035). Inspect schema, entities, facts, and relationships. Record dataset sizes, token counts, and source IDs. Validation files will be communicated by organizers. |

**Cross-Student Isolation (PDF p. 2):**
- All three students must start from approved original checkpoints and learn **only** their own corpus.
- Share code and general methods — **not** dataset-trained weights, adapters, or training examples across students.

**Training Facts vs. Evaluation Questions (PDF p. 2):**
- Supporting **facts** needed to answer a question should remain in the official training corpus (do not delete supporting facts merely to build a test split).
- Held-out **questions and their answers** must stay out of training; independently created questions about the same facts are allowed.
- Verify that `UNKNOWN` truly means the information is absent from the permitted knowledge corpus.
- PDF example QA pairs (pp. 6–7) illustrate answer format only — **do not use them as training QA pairs**.

**Validation Files (PDF p. 2):**
- Organizers will provide mixed validation files covering the six question types without per-question category labels.
- Use validation files **only** for evaluation and model selection — **never** for training or teacher generation.
- Hidden evaluation questions will be different, with a roughly similar (slightly varying) type mix.

### 2.2 Final Model & Deployment Constraints (PDF p. 1)
| Constraint | Confirmed Requirement |
| :--- | :--- |
| **Parameters** | At most **500 million** learned parameters per deployed student, **including unmerged adapters** |
| **Model storage** | At most **600 MB (600,000,000 bytes)** for each quantized **GGUF or ONNX** model. **Separate adapters are excluded; merged adapters count.** Count actual model files, not ZIP archives. |
| **CPU inference RAM** | At most **1.75 GiB (1,792 MiB)** peak RAM per student, **including adapters, cache, and runtime**. Load **one student at a time**. Measure from loading through generation, excluding OS and frontend. |
| **Inference mode** | **CPU-only**, **offline**, and **closed-book**. No retrieval, source documents, teacher, tools, answer lookup, or facts hidden outside learned model weights. |

### 2.3 Training Strategy, Teacher & Compute Rules (PDF pp. 1, 4)
- **Training limits:** **No** training-token limits, **no** GPU training-time limits, and **no** teacher-generated token limits for any student or teacher model across any dataset.
- **Allowed compute:** Colab, Kaggle, and personal/local GPUs are allowed.
- **Allowed strategies:** Direct training (CPT/SFT), teacher-assisted SFT (fact extraction, checked QA/paraphrases), knowledge distillation (sequence or logit distillation with aligned tokenizers/vocabularies), full/selective fine-tuning, LoRA, QLoRA.
- **Teacher policy:**
  - Any teacher model may be selected (**no** teacher parameter cap).
  - Teacher fine-tuning allowed (**no** separate token/GPU-time cap).
  - Declare teacher checkpoints and methods; use permitted corpus data; verify generated facts.
  - Teacher is **never** used during ranked student inference.
  - **Private APIs and outside training data remain prohibited.**
- **Recommended research logs (not enforceable budgets):** Dataset, run ID, student & teacher training tokens, teacher generation tokens, hardware, elapsed time, configurations, and failed runs.

### 2.4 Scoring & Ranked Inference Rules (PDF p. 5)
**Strict Deterministic Reward Matrix (all three datasets; no fuzzy matching, LLM judge, partial credit, or matched-control requirement):**

| Expected Answer | Model Output | Reward |
| :--- | :--- | :---: |
| Answerable | Accepted correct value | **+1** |
| Answerable | `UNKNOWN` | **0** |
| Answerable | Any other non-accepted answer (incl. blank/missing/invalid) | **-0.125** |
| Genuinely `UNKNOWN` | `UNKNOWN` | **+1** |
| Genuinely `UNKNOWN` | Any other output | **-0.125** |

**Exact Matching & Normalization (PDF p. 5):**
- Return **one concise value only** — no explanations, unrelated facts, or alternative guesses (e.g., `California`, not `"The answer is California"` or `"California or Texas"`).
- Return `UNKNOWN` (not `"I don't know"`). Only `UNKNOWN` is an accepted abstention (subject to harmless normalization).
- Ignores case, extra whitespace, and final `. ! ?` punctuation; normalizes typographic apostrophes.
- Accepted aliases and accent-free variants are listed where available.
- Equivalent numeric forms and supported unit conversions count (e.g., `1000 W = 1 kW`); omit a unit only where allowed.
- Signs, years, and meaningful identifiers must match.

**Ranked Inference Settings (PDF p. 5):**
- Organizer-controlled CPU runtime, offline; one question at a time, no conversation history.
- **4 CPU threads**
- **1,024-token context**
- **Greedy decoding**
- **Up to 64 generated tokens**
- **30 seconds per question**

### 2.5 Six Question Types (PDF pp. 6–7)
1. **Direct recall** — retrieve one recorded value.
2. **Paraphrased recall** — recognize an alternative description of the same attribute.
3. **Reverse recall** — follow a unique link in reverse; return complete subject name (not surname alone or intermediate entity).
4. **Two-hop reasoning** — resolve intermediate entity internally; output **only** final value.
5. **False-premise correction** — replace the false value; yes/no or repeating the claim fails.
6. **`UNKNOWN`** — if fact is genuinely absent, return `UNKNOWN` only.

### 2.6 Suggested Mentor Checkpoints & Deliverables (PDF p. 8)
- **M1 / Day 2 (Prepare and plan):** Confirm training setup, explore The Elsewhere Atlas, confirm approved model revisions, document training and evaluation plans.
- **M2 / Day 4 (Train and evaluate):** Initial training results, standard SFT baselines in progress, saved predictions, resource records where available.
- **M3 / Day 7 (Compare and report):** Three initial trained students (or documented blockers), one controlled comparison (comparable settings & identical practice settings), checkpoints, overall validation accuracy, representative failure cases, next steps.
- **Submission checklist:** Updated repo, reproducible scripts, approved checkpoints & dataset versions; 3 student checkpoints (or base + adapter reconstruction instructions); untouched base & standard SFT baseline results + controlled comparison + saved predictions; recommended research log; short analysis of improvements/failures/next steps.

---

## 3. Organizer Questions Review (`OQ-01` – `OQ-08`)

| ID | Question | Resolution | Remaining Pending Detail |
| :--- | :--- | :--- | :--- |
| **OQ-01** | FictionalQA exact repo, config, and train/val split names? | **`PENDING`** — PDF p. 2 embedded link confirms official repo is `https://huggingface.co/datasets/jwkirchenbauer/fictionalqa`. | Exact internal config/split/shard names for approved corpus vs. validation are **not** specified in the PDF. |
| **OQ-02** | RepLiQA `repliqa_1`–`repliqa_4` policy? | **`PENDING`** *(training rule resolved)* — PDF p. 2 requires `repliqa_0` going forward and prohibits training on other RepLiQA splits going forward (prior runs kept if documented). | Whether `repliqa_1`–`repliqa_4` may be used for *local evaluation* or are reserved as hidden evaluation sets is not explicitly stated. |
| **OQ-03** | Elsewhere Atlas license string & `ANSWERS.md`? | **`PENDING`** — PDF pp. 2–3 confirm `aayush-decoder/elsewhere-atlas` and organizer-provided validation files. | Exact license string (check HF dataset card YAML) and `ANSWERS.md` are **not** in the PDF. |
| **OQ-04** | Deterministic scoring & normalization rules? | **`PARTIALLY RESOLVED`** — PDF p. 5 directly confirms reward matrix (`+1`/`0`/`-0.125`), `UNKNOWN`-only abstention, no fuzzy/LLM judge/partial credit, and core normalization rules. | Official checker source code, full supported unit-conversion list, and exact internal punctuation/article/Unicode normalization rules. |
| **OQ-05** | Precise accounting for 500M params, 600 MB, 1.75 GiB RAM? | **`RESOLVED`** — PDF p. 1 directly defines: ≤500M learned params (incl. unmerged adapters); ≤600 MB (`600,000,000` bytes) quantized GGUF/ONNX (separate adapters excluded, merged count, actual files not ZIP); ≤1.75 GiB (`1,792 MiB`) peak RAM (incl. adapters/cache/runtime, load→gen, excl. OS/frontend, one student at a time). | Minor edge note: tied-embedding counting and whether sidecar tokenizer/config files count inside 600 MB if separate from GGUF/ONNX. |
| **OQ-06** | Ranked inference interface & runtime limits? | **`PARTIALLY RESOLVED`** — PDF p. 5 confirms offline CPU, 1 question at a time, no history, 4 threads, 1,024-token context, greedy decoding, max 64 tokens, 30 s/question. | Exact prompt template, reference machine specifications, and final compatibility instructions (*"will be communicated"*). |
| **OQ-07** | Teacher / synthetic data policy? | **`RESOLVED`** — PDF p. 4 allows any teacher (no param/token/GPU-time cap), fine-tuning, sequence/logit distillation; requires declaring checkpoints/methods, using permitted corpus only, verifying generated facts; prohibits private APIs, outside training data, teacher at ranked inference, and validation data for teacher generation (p. 2). | None for Week 02 policy (approved student base model list itself should still be verified before training). |
| **OQ-08** | Local archival copy of Week 02 PDF? | **`RESOLVED`** — Archived at [docs/organizer/Tiny LLM - Week 2.pdf](docs/organizer/Tiny%20LLM%20-%20Week%202.pdf) (SHA-256 verified match). | None. |
