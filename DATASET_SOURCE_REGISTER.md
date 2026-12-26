# Dataset Source Register — Genesis 2.0 Neutron Star

> **Role:** Person 1 — Data Engineering and Evaluation Lead  
> **Workspace:** `D:\neutron_star` (user-confirmed override of `D:\neutron-star-2026`, which does not exist on disk)  
> **Status:** Preliminary public-source verification completed; **local official competition documentation is missing**, so full verification against competition docs is **BLOCKED** pending those files.  
> **Date:** 2026-12-26  
> **Downloads performed:** None (verification only, per Day 1 constraints)

---

## 0. Local Documentation Verification Status

The following project documents referenced in the Day 1 brief were checked inside `D:\neutron_star`:

| Document | Status in `D:\neutron_star` | Notes |
| :--- | :--- | :--- |
| `README.md` | **MISSING** | Not found in workspace |
| `CHECKS.md` | **MISSING** | Not found in workspace |
| `RESEARCH_PLAN.md` | **MISSING** | Not found in workspace |
| `WEEK02_SPECIFICATION.md` | **MISSING** | Not found in workspace |
| `DATASET_EXPLORATION_PLAN.md` | **MISSING** | Not found in workspace |

**Git state (read-only check):** `D:\neutron_star` is initialized on branch `main` with **no commits yet**, empty working tree, and remote `origin` set to `https://github.com/krushang15THECODER/neutron_star.git`. No commits, pulls, or pushes were performed.

Because those documents are absent, **Step 3 ("Verify each source against the available official competition documentation") could not be completed locally.** All source details below are verified only against publicly indexed Hugging Face, GitHub, and arXiv pages — **not** against the team's/competition's official spec files.

---

## 1. Dataset Source Register

| Dataset Name | Official Source | Repository / Download Link | Required Split (Training vs. Validation) | Access Status | Verification Evidence | Outstanding Questions |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Dataset A — FictionalQA** | John Kirchenbauer et al., University of Maryland (Tom Goldstein's Lab); paper *FictionalQA: A Dataset for Studying Memorization and Knowledge Acquisition* (arXiv:2506.05639) | **Main HF dataset:** https://huggingface.co/datasets/jwkirchenbauer/fictionalqa<br>**Training splits HF repo:** https://huggingface.co/datasets/jwkirchenbauer/fictionalqa_training_splits<br>**Curated HF collection:** https://huggingface.co/collections/tomg-group-umd/fictionalqa-68462c09c97e860922609e9e<br>**GitHub codebase:** https://github.com/jwkirchenbauer/fictionalqa<br>**Paper:** https://arxiv.org/abs/2506.05639 | **Not yet confirmed against competition docs.** Upstream HF repos store Parquet shards covering multiple subsets/configurations (including event/document splits, closed-domain/closed-book/open-book QA, and validation partitions such as `valratio0.33`). | **Public / Not gated** (MIT License confirmed via HF search metadata). No HF approval form required; optional HF token only if rate-limited. **Blocked for competition compliance** until official docs confirm the exact repo/config/split. | Public HF dataset card metadata, GitHub repo metadata, and arXiv:2506.05639 confirm `jwkirchenbauer/fictionalqa` and `jwkirchenbauer/fictionalqa_training_splits` are official MIT-licensed Parquet datasets. | 1. Does Neutron Star require `jwkirchenbauer/fictionalqa`, `jwkirchenbauer/fictionalqa_training_splits`, or both?<br>2. Which exact configuration/split/file is **training** vs. **validation**?<br>3. Are source IDs exposed as a column in the chosen split?<br>4. Exact license/pin revision (commit hash) required by `CHECKS.md`?<br>5. Confirm whether verbatim/fact-memorization subsets overlap with any held-out evaluation set. |
| **Dataset B — RepLiQA** | ServiceNow AI Research (*RepLiQA: A Question-Answering Dataset for Benchmarking LLMs on Unseen Reference Content*) | **Official HF dataset:** https://huggingface.co/datasets/ServiceNow/repliqa | **Required split per brief:** `repliqa_0` (designated as **training split** in the Day 1 brief).<br>*Note:* Upstream ServiceNow released `repliqa_0` through `repliqa_4` progressively as evaluation splits. **Validation split not confirmed** in local docs (do not assume `repliqa_1`–`repliqa_4` without checking competition rules). | **Public / Not gated** (CC-BY-4.0 license confirmed via HF search metadata). Accessible via `datasets.load_dataset("ServiceNow/repliqa", split="repliqa_0")`. No approval form required. **Partially verified** (competition rule check still pending). | Public HF dataset card confirms `ServiceNow/repliqa` under `cc-by-4.0` with progressive splits `repliqa_0` (2024-06-12) through `repliqa_4` (2025-06-09) and fields including `document_id`, `document_extracted`, `question`, `answer` (exact full column list to be verified after authorized download). | 1. Confirm in official competition docs that **only** `repliqa_0` is allowed for training and whether `repliqa_1`–`repliqa_4` are forbidden or used as validation/hidden test.<br>2. Confirm document length distribution and tokenization budget (measured after authorized inspection, not assumed).<br>3. Are any unanswerable/null-answer rows present in `repliqa_0`?<br>4. Confirm exact HF revision hash to pin for reproducibility. |
| **Dataset C — The Elsewhere Atlas** | Aayush Prasad (`aayush-decoder`) — explicitly labeled **"Dataset C for the Neutron Star Tiny LLM track"** on Hugging Face | **Official HF dataset:** https://huggingface.co/datasets/aayush-decoder/elsewhere-atlas<br>*(Note: Hosted on **Hugging Face Datasets**, not GitHub.)* | **`corpus` configuration** → **Training data** (90,111 English passages; documented fields: `id`, `text`).<br>**`practice` configuration** → **Local evaluation / validation data** (500 public practice questions; documented fields: `question_id`, `question`, `expected_answer`, `accepted_answers`).<br>Hidden/official leaderboard test set is **not** in this listing (to be confirmed). | **Public / Not gated** (accessible via `datasets.load_dataset("aayush-decoder/elsewhere-atlas", "corpus")` and `load_dataset("aayush-decoder/elsewhere-atlas", "practice")`). **Exact license string unverified** in search snippets — inspect dataset card YAML directly before redistribution/submission. **Blocked for full doc verification** until local competition docs are present. | Public HF dataset card snippet explicitly identifies `aayush-decoder/elsewhere-atlas` as *"The Elsewhere Atlas (Dataset C for the Neutron Star Tiny LLM track)"*, documents 90,111 `corpus` passages (`id`, `text`) and 500 `practice` questions (`question_id`, `question`, `expected_answer`, `accepted_answers`), cites `ANSWERS.md`, and defines the question mix (30% direct recall, 25% paraphrased recall, 15% reverse recall, 10% two-hop reasoning, 10% false-premise correction, 10% missing information; `UNKNOWN` for missing attributes; facts through 2035). | 1. What is the **exact license** declared in the HF dataset card YAML?<br>2. Are entity IDs or knowledge-graph/relationship tables stored separately, or encoded as narrative text inside `corpus.text` with passage `id` only?<br>3. Does `ANSWERS.md` define exact normalization rules for Exact Match scoring?<br>4. Is there a separate hidden official test split, and what are the anti-leakage rules regarding `practice` (must never be trained on)?<br>5. Verify whether `corpus` contains duplicate/overlapping facts across IDs and confirm exact HF commit hash to pin. |

---

## 2. Access Methods, Permissions & Authentication Summary

| Dataset | Access Method (for future authorized step) | Authentication Required? | License | Terms / Gating Check |
| :--- | :--- | :--- | :--- | :--- |
| **FictionalQA** | `datasets.load_dataset(...)` from Hugging Face Hub (Parquet shards via Git LFS / Xet) | No (public, non-gated); HF token only recommended to avoid anonymous rate limits | MIT | Not gated |
| **RepLiQA (`repliqa_0`)** | `datasets.load_dataset("ServiceNow/repliqa", split="repliqa_0")` | No (public, non-gated); HF token only recommended to avoid anonymous rate limits | CC-BY-4.0 | Not gated |
| **The Elsewhere Atlas** | `datasets.load_dataset("aayush-decoder/elsewhere-atlas", "corpus")` and `"practice"` | No (public, non-gated); HF token only recommended to avoid anonymous rate limits | **Unverified** (check HF card YAML) | Not gated (per public search results; re-check directly before download) |

> **Important:** Do **not** run any `load_dataset(...)` or download commands until the official competition documentation is checked and the team approves the download and inspection procedure.

---

## 3. Training vs. Validation Data Summary

| Dataset | Training Data | Validation / Local Evaluation Data | Status |
| :--- | :--- | :--- | :--- |
| **FictionalQA** | *Pending official spec confirmation* (candidates exist across `jwkirchenbauer/fictionalqa` and `jwkirchenbauer/fictionalqa_training_splits`) | *Pending official spec confirmation* | Needs `README.md` / `CHECKS.md` / `RESEARCH_PLAN.md` |
| **RepLiQA** | `repliqa_0` (per Day 1 brief) | *Pending official spec confirmation* (do **not** use `repliqa_1`–`repliqa_4` without explicit permission) | Needs official competition doc verification |
| **The Elsewhere Atlas** | `corpus` configuration (90,111 English passages: `id`, `text`) | `practice` configuration (500 public practice questions: `question_id`, `question`, `expected_answer`, `accepted_answers`) — **for evaluation only; feed only `question` to the model** | Verified against HF dataset card snippet; needs `ANSWERS.md` and official competition doc cross-check |

---

## 4. Blockers & Immediate Next Actions

1. **BLOCKED — Missing Local Project Documents:** `D:\neutron_star` has no files yet (`README.md`, `CHECKS.md`, `RESEARCH_PLAN.md`, `WEEK02_SPECIFICATION.md`, `DATASET_EXPLORATION_PLAN.md` are all missing). Place those files in `D:\neutron_star` (or share them) so every entry above can be cross-verified against official competition rules and Exact Match criteria.
2. **BLOCKED — FictionalQA Exact Split/Config Ambiguity:** Two official HF repos exist (`jwkirchenbauer/fictionalqa` and `jwkirchenbauer/fictionalqa_training_splits`). Do not download either until the competition doc specifies the exact repo, config, and split.
3. **UNVERIFIED — Elsewhere Atlas License & `ANSWERS.md`:** License metadata did not appear in web-search snippets; check the HF repository page directly (without downloading data files) or read its card YAML before committing to use.
4. **UNVERIFIED — Full Dataset Schemas & Record Inspection:** Per Day 1 rules, no files were downloaded. Schemas listed above reflect only publicly indexed dataset card snippets; actual column names, data types, nulls, source IDs, and document lengths must be verified during Step 2 (authorized download & inspection).
