# Data Ingestion Framework (`docs/DATA_INGESTION.md`)

> **Workspace:** `D:\neutron_star`  
> **Scope:** Reusable, schema-agnostic ingestion infrastructure under `src/data/`.  
> **Status:** Ready for future authorized dataset inspection. No real datasets have been downloaded or accessed, and no official dataset schemas are hardcoded.

---

## 1. Architecture

The framework separates concerns into five small modules under `src/data/`:

| Module | Responsibility | External Dependencies |
| :--- | :--- | :--- |
| [models.py](../src/data/models.py) | Immutable dataclasses (`LoadedDataset`, `DatasetMetadata`, `FieldMapping`, `MappedRecord`, reports), custom exceptions, and recursive `freeze_value` / `unfreeze_value` helpers | None (stdlib only) |
| [loaders.py](../src/data/loaders.py) | Read-only file loading (`json`, `jsonl`, `csv`, optional `parquet`), format detection, SHA-256 provenance hashing, informative parse errors | Stdlib only for JSON/JSONL/CSV; optional `pyarrow` or `pandas` for Parquet |
| [mapping.py](../src/data/mapping.py) | Caller-configured field projection (`apply_field_mapping`) that always preserves `source_id` and untouched `original` records | None (stdlib only) |
| [validation.py](../src/data/validation.py) | Generic schema inspection, missing-value detection, and exact/subset/ID duplicate checking | None (stdlib only) |
| [reporting.py](../src/data/reporting.py) | Generic summary statistics (including string character lengths), plain-text formatting, and JSON report writing | None (stdlib only) |

### Key Guarantees
- **Raw immutability:** Input files are opened read-only and hashed via SHA-256. Loaded records are deep-frozen (`MappingProxyType` / `tuple`) so accidental in-memory mutation raises `TypeError`. `write_summary_json` refuses to overwrite the raw input path.
- **No schema assumptions:** No column names for FictionalQA, RepLiQA, or The Elsewhere Atlas appear anywhere in `src/data/`.
- **No auto-installs:** Missing optional Parquet libraries raise `MissingDependencyError` with clear instructions instead of installing packages.

---

## 2. Supported Formats

| Format | Extension | Backend | Notes |
| :--- | :--- | :--- | :--- |
| **JSON** | `.json` | Python stdlib `json` | Accepts a top-level array of objects, or a top-level object with an explicit `records_key`. Empty/whitespace files raise `MalformedRecordError`; `[]` is a valid empty dataset. |
| **JSONL** | `.jsonl` | Python stdlib `json` | Streams line by line, skips blank lines, cites 1-based line numbers on errors. Empty files yield 0 records. |
| **CSV** | `.csv` | Python stdlib `csv.DictReader` | Detects duplicate headers and (when `strict_columns=True`) rows with extra or missing columns, citing 1-based row numbers. Empty or header-only files yield 0 records. |
| **Parquet** | `.parquet` | Optional `pyarrow` (preferred) or `pandas` | Checked lazily via `importlib.util.find_spec`. Currently **unavailable** in `.venv` (only `pip` is installed). |

---

## 3. Usage Example (Generic / Synthetic)

```python
from src.data import (
    FieldMapping,
    apply_field_mapping,
    format_summary_text,
    load_dataset,
    summarize_dataset,
    write_summary_json,
)

# 1. Read-only load (auto-detects format from extension)
dataset = load_dataset("path/to/synthetic.jsonl")

# 2. Validate & summarize without assuming any schema
summary = summarize_dataset(dataset)
print(format_summary_text(summary))
write_summary_json(summary, "results/synthetic_summary.json")

# 3. Project through an explicit caller-supplied mapping (preserves original + source ID)
mapping = FieldMapping(
    field_map={"prompt_text": "some_raw_col"},
    source_id_field="some_id_col",
    keep_unmapped=True,
)
mapped = apply_field_mapping(dataset, mapping, strict=True)
```

---

## 4. Known Limitations
1. **Parquet backend not yet installed:** `load_parquet()` requires `pyarrow` or `pandas` (intentionally deferred until Phase 2 package installation is approved).
2. **In-memory storage:** `load_dataset()` holds loaded records in memory as immutable tuples; for very large corpora in future phases, a streaming iterator API can be added without changing `validation` or `mapping` interfaces.
3. **CSV typing:** `csv.DictReader` returns all cell values as strings (`str`); type coercion is intentionally deferred until official dataset schemas are confirmed.
4. **No fuzzy/near-duplicate matching yet:** `detect_duplicates()` currently covers exact full-record duplicates (order-independent nested dict fingerprints), explicit `subset` duplicates, and explicit `source_id_field` collisions. Near-duplicate leakage checks belong in a later evaluation/leakage phase.
5. **No official evaluation checker:** The Week 02 deterministic scorer (`+1` / `0` / `-0.125`) is intentionally excluded from this module.

---

## 5. Adding Dataset-Specific Mappings (After Organizer Confirmation)

Once `OQ-01`–`OQ-03` are resolved and downloads are approved:
1. Inspect each raw split with `load_dataset()` + `summarize_dataset()` and record verified column names and dtypes in [DATA_SCHEMA.md](../DATA_SCHEMA.md).
2. Define explicit, dataset-specific `FieldMapping` configs under `configs/` (keeping FictionalQA, RepLiQA `repliqa_0`, and The Elsewhere Atlas isolated from one another).
3. Pass validation/practice files strictly from `data/eval/` and keep training files strictly under `data/raw/` → `data/processed/`.
4. Write thin dataset-specific adapter scripts (outside this core generic module) that invoke `apply_field_mapping` while preserving every original record and source ID.

---

## 6. Running Unit Tests

Tests use Python's stdlib `unittest` and operate solely on temporary synthetic files:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
