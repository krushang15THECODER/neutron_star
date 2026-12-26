"""Immutable data models and exceptions for generic dataset ingestion.

No dataset-specific schemas or column names are defined here. All loaded
records are stored as deep-frozen structures so raw data cannot be mutated
in place by downstream code.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any

Record = Mapping[str, Any]


class DatasetIngestionError(Exception):
    """Base exception for dataset ingestion failures."""


class UnsupportedFormatError(DatasetIngestionError):
    """Raised when a file extension or requested format is not supported."""


class MissingDependencyError(DatasetIngestionError):
    """Raised when an optional dependency required for a format is missing."""


class MalformedRecordError(DatasetIngestionError):
    """Raised when input content or a record cannot be parsed safely."""


class FieldMappingError(DatasetIngestionError):
    """Raised when a configured field mapping cannot be applied strictly."""


def freeze_value(value: Any) -> Any:
    """Recursively convert mutable containers into read-only equivalents.

    Dicts become ``MappingProxyType`` views and lists become tuples.
    Sets become frozensets. Scalar values are returned as-is.
    """
    if isinstance(value, Mapping):
        return MappingProxyType({str(k): freeze_value(v) for k, v in value.items()})
    if isinstance(value, list):
        return tuple(freeze_value(item) for item in value)
    if isinstance(value, tuple):
        return tuple(freeze_value(item) for item in value)
    if isinstance(value, set):
        return frozenset(freeze_value(item) for item in value)
    return value


def unfreeze_value(value: Any) -> Any:
    """Recursively convert frozen structures into plain JSON-serializable containers."""
    if isinstance(value, Mapping):
        return {str(k): unfreeze_value(v) for k, v in value.items()}
    if isinstance(value, tuple):
        return [unfreeze_value(item) for item in value]
    if isinstance(value, frozenset):
        return sorted(unfreeze_value(item) for item in value)
    return value


@dataclass(frozen=True)
class DatasetMetadata:
    """Provenance metadata captured during read-only loading."""

    source_path: str
    file_format: str
    sha256: str
    record_count: int
    file_size_bytes: int
    encoding: str | None = None
    declared_fields: tuple[str, ...] = ()
    records_key: str | None = None


@dataclass(frozen=True)
class LoadedDataset:
    """Immutable container for records loaded from a single raw file."""

    metadata: DatasetMetadata
    records: tuple[Record, ...]

    def __len__(self) -> int:
        return len(self.records)


@dataclass(frozen=True)
class FieldMapping:
    """Explicit, caller-provided mapping from target names to raw field names.

    Attributes:
        field_map: Mapping of ``target_field_name -> source_field_name``.
        source_id_field: Optional raw column name holding the original record ID.
        keep_unmapped: If True, unmapped source fields are also included in
            the ``mapped`` view under their original names.
    """

    field_map: Mapping[str, str] = field(default_factory=dict)
    source_id_field: str | None = None
    keep_unmapped: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, "field_map", MappingProxyType(dict(self.field_map)))


@dataclass(frozen=True)
class MappedRecord:
    """A mapped record that always preserves its source ID and raw original."""

    record_index: int
    source_id: Any
    source_id_field: str | None
    mapped: Record
    original: Record


@dataclass(frozen=True)
class SchemaFieldInfo:
    """Observed type and presence information for a single raw field."""

    name: str
    present_count: int
    absent_count: int
    observed_types: tuple[str, ...]
    has_mixed_types: bool


@dataclass(frozen=True)
class SchemaReport:
    """Schema inspection summary inferred solely from loaded records."""

    total_records: int
    field_count: int
    fields: tuple[SchemaFieldInfo, ...]


@dataclass(frozen=True)
class MissingFieldInfo:
    """Missing-value statistics for a single field."""

    name: str
    absent_count: int
    null_count: int
    empty_string_count: int
    token_match_count: int
    total_missing: int
    missing_rate: float
    sample_indices: tuple[int, ...]


@dataclass(frozen=True)
class MissingValueReport:
    """Aggregate missing-value findings across all observed fields."""

    total_records: int
    extra_missing_tokens: tuple[str, ...]
    fields_with_missing: tuple[MissingFieldInfo, ...]
    total_missing_cells: int


@dataclass(frozen=True)
class DuplicateGroup:
    """Indices sharing an identical record fingerprint, subset key, or ID."""

    key_preview: str
    indices: tuple[int, ...]


@dataclass(frozen=True)
class DuplicateReport:
    """Duplicate detection findings for full records, optional subsets, and IDs."""

    total_records: int
    exact_duplicate_groups: tuple[DuplicateGroup, ...]
    exact_duplicate_extra_rows: int
    subset_fields: tuple[str, ...] | None = None
    subset_duplicate_groups: tuple[DuplicateGroup, ...] = ()
    subset_duplicate_extra_rows: int = 0
    source_id_field: str | None = None
    source_id_duplicate_groups: tuple[DuplicateGroup, ...] = ()
    source_id_duplicate_extra_rows: int = 0


@dataclass(frozen=True)
class ValidationReport:
    """Combined read-only validation output."""

    is_empty: bool
    schema: SchemaReport
    missing_values: MissingValueReport
    duplicates: DuplicateReport


@dataclass(frozen=True)
class TextFieldStats:
    """Character-length statistics for a field containing string values."""

    name: str
    string_count: int
    min_chars: int
    max_chars: int
    mean_chars: float


@dataclass(frozen=True)
class DatasetSummary:
    """Complete read-only summary report for a loaded dataset."""

    metadata: DatasetMetadata
    validation: ValidationReport
    text_stats: tuple[TextFieldStats, ...]
