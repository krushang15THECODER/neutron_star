"""Schema inspection, missing-value detection, and duplicate checking.

All checks operate strictly on the observed records inside a ``LoadedDataset``
without assuming any dataset-specific column names or performing file I/O.
"""

from __future__ import annotations

import json
from collections import defaultdict
from collections.abc import Sequence
from typing import Any

from .models import (
    DuplicateGroup,
    DuplicateReport,
    LoadedDataset,
    MissingFieldInfo,
    MissingValueReport,
    SchemaFieldInfo,
    SchemaReport,
    ValidationReport,
    unfreeze_value,
)


def _type_label(value: Any) -> str:
    """Return a clean, deterministic type name (distinguishing bool from int)."""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, int):
        return "int"
    if isinstance(value, float):
        return "float"
    if isinstance(value, str):
        return "str"
    if isinstance(value, (list, tuple)):
        return "list"
    if isinstance(value, dict) or hasattr(value, "keys"):
        return "object"
    return type(value).__name__


def _collect_field_order(dataset: LoadedDataset) -> tuple[str, ...]:
    """Return observed field names plus any declared headers in stable order."""
    seen: dict[str, None] = {}
    for name in dataset.metadata.declared_fields:
        seen.setdefault(name, None)
    for record in dataset.records:
        for key in record.keys():
            seen.setdefault(key, None)
    return tuple(seen.keys())


def inspect_schema(dataset: LoadedDataset) -> SchemaReport:
    """Infer field presence and observed value types without schema assumptions."""
    total = len(dataset.records)
    field_names = _collect_field_order(dataset)
    presence: dict[str, int] = defaultdict(int)
    type_sets: dict[str, set[str]] = defaultdict(set)

    for record in dataset.records:
        for key, value in record.items():
            presence[key] += 1
            type_sets[key].add(_type_label(value))

    field_infos: list[SchemaFieldInfo] = []
    for name in field_names:
        observed = tuple(sorted(type_sets.get(name, set())))
        non_null_types = [t for t in observed if t != "null"]
        present = presence.get(name, 0)
        field_infos.append(
            SchemaFieldInfo(
                name=name,
                present_count=present,
                absent_count=total - present,
                observed_types=observed,
                has_mixed_types=len(non_null_types) > 1,
            )
        )

    return SchemaReport(
        total_records=total,
        field_count=len(field_infos),
        fields=tuple(field_infos),
    )


def detect_missing_values(
    dataset: LoadedDataset,
    *,
    extra_missing_tokens: Sequence[str] = (),
    max_sample_indices: int = 5,
) -> MissingValueReport:
    """Detect absent keys, ``None``, blank strings, and optional missing tokens.

    Numeric ``0`` and boolean ``False`` are never classified as missing.
    ``extra_missing_tokens`` defaults to empty so no sentinel strings are assumed.
    """
    total = len(dataset.records)
    field_names = _collect_field_order(dataset)
    normalized_tokens = tuple(extra_missing_tokens)
    token_set = frozenset(normalized_tokens)

    absent_counts: dict[str, int] = defaultdict(int)
    null_counts: dict[str, int] = defaultdict(int)
    empty_counts: dict[str, int] = defaultdict(int)
    token_counts: dict[str, int] = defaultdict(int)
    samples: dict[str, list[int]] = defaultdict(list)

    for idx, record in enumerate(dataset.records):
        for name in field_names:
            if name not in record:
                absent_counts[name] += 1
                if len(samples[name]) < max_sample_indices:
                    samples[name].append(idx)
                continue

            value = record[name]
            is_missing = False
            if value is None:
                null_counts[name] += 1
                is_missing = True
            elif isinstance(value, str):
                if not value.strip():
                    empty_counts[name] += 1
                    is_missing = True
                elif token_set and value.strip() in token_set:
                    token_counts[name] += 1
                    is_missing = True

            if is_missing and len(samples[name]) < max_sample_indices:
                samples[name].append(idx)

    fields_with_missing: list[MissingFieldInfo] = []
    total_missing_cells = 0
    for name in field_names:
        total_missing = (
            absent_counts[name]
            + null_counts[name]
            + empty_counts[name]
            + token_counts[name]
        )
        if total_missing == 0:
            continue
        total_missing_cells += total_missing
        fields_with_missing.append(
            MissingFieldInfo(
                name=name,
                absent_count=absent_counts[name],
                null_count=null_counts[name],
                empty_string_count=empty_counts[name],
                token_match_count=token_counts[name],
                total_missing=total_missing,
                missing_rate=round(total_missing / total, 6) if total else 0.0,
                sample_indices=tuple(samples[name]),
            )
        )

    return MissingValueReport(
        total_records=total,
        extra_missing_tokens=normalized_tokens,
        fields_with_missing=tuple(fields_with_missing),
        total_missing_cells=total_missing_cells,
    )


def _canonical_fingerprint(value: Any) -> str:
    """Create a deterministic string fingerprint independent of dict key order."""
    plain = unfreeze_value(value)
    return json.dumps(plain, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def _group_duplicates(
    keys: Sequence[str],
    *,
    preview_limit: int = 120,
) -> tuple[tuple[DuplicateGroup, ...], int]:
    buckets: dict[str, list[int]] = defaultdict(list)
    for idx, key in enumerate(keys):
        buckets[key].append(idx)

    groups: list[DuplicateGroup] = []
    extra_rows = 0
    for key, indices in buckets.items():
        if len(indices) > 1:
            preview = key if len(key) <= preview_limit else f"{key[:preview_limit]}..."
            groups.append(DuplicateGroup(key_preview=preview, indices=tuple(indices)))
            extra_rows += len(indices) - 1
    return tuple(groups), extra_rows


def detect_duplicates(
    dataset: LoadedDataset,
    *,
    subset: Sequence[str] | None = None,
    source_id_field: str | None = None,
) -> DuplicateReport:
    """Detect exact full-record duplicates plus optional subset or ID collisions."""
    exact_keys = [_canonical_fingerprint(record) for record in dataset.records]
    exact_groups, exact_extra = _group_duplicates(exact_keys)

    subset_tuple: tuple[str, ...] | None = None
    subset_groups: tuple[DuplicateGroup, ...] = ()
    subset_extra = 0
    if subset:
        subset_tuple = tuple(subset)
        subset_keys = [
            _canonical_fingerprint({col: record.get(col) for col in subset_tuple})
            for record in dataset.records
        ]
        subset_groups, subset_extra = _group_duplicates(subset_keys)

    id_groups: tuple[DuplicateGroup, ...] = ()
    id_extra = 0
    if source_id_field is not None:
        id_keys: list[str] = []
        id_indices: list[int] = []
        for idx, record in enumerate(dataset.records):
            if source_id_field in record and record[source_id_field] is not None:
                id_keys.append(_canonical_fingerprint(record[source_id_field]))
                id_indices.append(idx)
        buckets: dict[str, list[int]] = defaultdict(list)
        for idx, key in zip(id_indices, id_keys):
            buckets[key].append(idx)
        found_id_groups: list[DuplicateGroup] = []
        for key, indices in buckets.items():
            if len(indices) > 1:
                found_id_groups.append(
                    DuplicateGroup(key_preview=key, indices=tuple(indices))
                )
                id_extra += len(indices) - 1
        id_groups = tuple(found_id_groups)

    return DuplicateReport(
        total_records=len(dataset.records),
        exact_duplicate_groups=exact_groups,
        exact_duplicate_extra_rows=exact_extra,
        subset_fields=subset_tuple,
        subset_duplicate_groups=subset_groups,
        subset_duplicate_extra_rows=subset_extra,
        source_id_field=source_id_field,
        source_id_duplicate_groups=id_groups,
        source_id_duplicate_extra_rows=id_extra,
    )


def validate_dataset(
    dataset: LoadedDataset,
    *,
    subset: Sequence[str] | None = None,
    source_id_field: str | None = None,
    extra_missing_tokens: Sequence[str] = (),
) -> ValidationReport:
    """Run schema inspection, missing-value checks, and duplicate detection."""
    return ValidationReport(
        is_empty=len(dataset.records) == 0,
        schema=inspect_schema(dataset),
        missing_values=detect_missing_values(
            dataset,
            extra_missing_tokens=extra_missing_tokens,
        ),
        duplicates=detect_duplicates(
            dataset,
            subset=subset,
            source_id_field=source_id_field,
        ),
    )
