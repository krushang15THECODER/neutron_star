"""Summary statistics and report formatting for loaded datasets.

This module performs no raw dataset modifications and writes output files only
to explicit caller-provided report paths.
"""

from __future__ import annotations

import json
from collections import defaultdict
from collections.abc import Sequence
from dataclasses import asdict
from pathlib import Path
from typing import Any

from .models import (
    DatasetSummary,
    LoadedDataset,
    TextFieldStats,
    ValidationReport,
    unfreeze_value,
)
from .validation import validate_dataset


def _compute_text_stats(dataset: LoadedDataset) -> tuple[TextFieldStats, ...]:
    lengths: dict[str, list[int]] = defaultdict(list)
    for record in dataset.records:
        for key, value in record.items():
            if isinstance(value, str):
                lengths[key].append(len(value))

    stats: list[TextFieldStats] = []
    for name in sorted(lengths.keys()):
        values = lengths[name]
        stats.append(
            TextFieldStats(
                name=name,
                string_count=len(values),
                min_chars=min(values),
                max_chars=max(values),
                mean_chars=round(sum(values) / len(values), 2),
            )
        )
    return tuple(stats)


def summarize_dataset(
    dataset: LoadedDataset,
    validation: ValidationReport | None = None,
    *,
    subset: Sequence[str] | None = None,
    source_id_field: str | None = None,
    extra_missing_tokens: Sequence[str] = (),
) -> DatasetSummary:
    """Build a generic ``DatasetSummary`` combining metadata, validation, and text lengths."""
    report = (
        validation
        if validation is not None
        else validate_dataset(
            dataset,
            subset=subset,
            source_id_field=source_id_field,
            extra_missing_tokens=extra_missing_tokens,
        )
    )
    return DatasetSummary(
        metadata=dataset.metadata,
        validation=report,
        text_stats=_compute_text_stats(dataset),
    )


def summary_to_dict(summary: DatasetSummary) -> dict[str, Any]:
    """Convert a ``DatasetSummary`` into a plain JSON-serializable dictionary."""
    return unfreeze_value(asdict(summary))


def format_summary_text(summary: DatasetSummary) -> str:
    """Render a human-readable summary report."""
    meta = summary.metadata
    val = summary.validation
    lines = [
        f"Dataset Summary: {meta.source_path}",
        f"Format: {meta.file_format} | Records: {meta.record_count} | Size: {meta.file_size_bytes} bytes",
        f"SHA-256: {meta.sha256}",
        f"Empty: {val.is_empty} | Fields observed: {val.schema.field_count}",
        "",
        "Schema:",
    ]

    if not val.schema.fields:
        lines.append("  (no fields observed)")
    else:
        for field in val.schema.fields:
            mixed = " [MIXED TYPES]" if field.has_mixed_types else ""
            types_str = ", ".join(field.observed_types) if field.observed_types else "none"
            lines.append(
                f"  - {field.name}: present={field.present_count}, "
                f"absent={field.absent_count}, types=[{types_str}]{mixed}"
            )

    lines.append("")
    lines.append(f"Missing Values (total missing cells: {val.missing_values.total_missing_cells}):")
    if not val.missing_values.fields_with_missing:
        lines.append("  (none detected)")
    else:
        for mf in val.missing_values.fields_with_missing:
            lines.append(
                f"  - {mf.name}: total={mf.total_missing} ({mf.missing_rate:.2%}) "
                f"[absent={mf.absent_count}, null={mf.null_count}, "
                f"empty={mf.empty_string_count}, token={mf.token_match_count}]"
            )

    lines.append("")
    lines.append("Duplicates:")
    lines.append(
        f"  - Exact full-record duplicate groups: {len(val.duplicates.exact_duplicate_groups)} "
        f"(extra rows: {val.duplicates.exact_duplicate_extra_rows})"
    )
    if val.duplicates.subset_fields is not None:
        lines.append(
            f"  - Subset {list(val.duplicates.subset_fields)} duplicate groups: "
            f"{len(val.duplicates.subset_duplicate_groups)} "
            f"(extra rows: {val.duplicates.subset_duplicate_extra_rows})"
        )
    if val.duplicates.source_id_field is not None:
        lines.append(
            f"  - Source ID {val.duplicates.source_id_field!r} duplicate groups: "
            f"{len(val.duplicates.source_id_duplicate_groups)} "
            f"(extra rows: {val.duplicates.source_id_duplicate_extra_rows})"
        )

    lines.append("")
    lines.append("Text Field Character Lengths:")
    if not summary.text_stats:
        lines.append("  (no string fields observed)")
    else:
        for ts in summary.text_stats:
            lines.append(
                f"  - {ts.name}: n={ts.string_count}, min={ts.min_chars}, "
                f"mean={ts.mean_chars}, max={ts.max_chars}"
            )

    return "\n".join(lines)


def write_summary_json(summary: DatasetSummary, output_path: str | Path) -> Path:
    """Write the summary report as formatted JSON to ``output_path``."""
    target = Path(output_path)
    source = Path(summary.metadata.source_path)
    if target.resolve() == source.resolve():
        raise ValueError(
            f"Refusing to overwrite raw dataset file {source} with summary report."
        )
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(summary_to_dict(summary), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return target
