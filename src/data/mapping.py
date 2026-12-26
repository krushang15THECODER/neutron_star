"""Configurable field mapping while preserving original records and source IDs.

No dataset-specific column names are hardcoded here. Callers supply an explicit
``FieldMapping`` after confirming the official schema for each dataset.
"""

from __future__ import annotations

from typing import Any

from .models import (
    FieldMapping,
    FieldMappingError,
    LoadedDataset,
    MappedRecord,
    freeze_value,
)


def apply_field_mapping(
    dataset: LoadedDataset,
    mapping: FieldMapping,
    *,
    strict: bool = True,
) -> tuple[MappedRecord, ...]:
    """Project a ``LoadedDataset`` through an explicit ``FieldMapping``.

    Every returned ``MappedRecord`` retains:
    - ``record_index``: 0-based position in the source dataset.
    - ``source_id``: value read from ``mapping.source_id_field`` (or ``None`` if
      not configured or absent in non-strict mode).
    - ``source_id_field``: the configured ID column name, if any.
    - ``mapped``: frozen dict containing the mapped target fields (plus unmapped
      source fields when ``mapping.keep_unmapped`` is True).
    - ``original``: the exact untouched frozen record from ``dataset``.

    Raises:
        FieldMappingError: In strict mode, when a configured ``source_id_field``
            or mapped source field is missing from any record.
    """
    mapped_records: list[MappedRecord] = []
    mapped_source_names = set(mapping.field_map.values())

    for idx, record in enumerate(dataset.records):
        source_id: Any = None
        if mapping.source_id_field is not None:
            if mapping.source_id_field not in record:
                if strict:
                    raise FieldMappingError(
                        f"Configured source_id_field={mapping.source_id_field!r} "
                        f"missing in record {idx} of {dataset.metadata.source_path}. "
                        f"Available fields: {sorted(record.keys())}."
                    )
            else:
                source_id = record[mapping.source_id_field]

        projected: dict[str, Any] = {}
        for target_name, source_name in mapping.field_map.items():
            if source_name not in record:
                if strict:
                    raise FieldMappingError(
                        f"Mapped source field {source_name!r} (for target {target_name!r}) "
                        f"missing in record {idx} of {dataset.metadata.source_path}. "
                        f"Available fields: {sorted(record.keys())}."
                    )
                projected[target_name] = None
            else:
                projected[target_name] = record[source_name]

        if mapping.keep_unmapped:
            for key, value in record.items():
                if key not in mapped_source_names and key not in projected:
                    projected[key] = value

        mapped_records.append(
            MappedRecord(
                record_index=idx,
                source_id=source_id,
                source_id_field=mapping.source_id_field,
                mapped=freeze_value(projected),
                original=record,
            )
        )

    return tuple(mapped_records)
