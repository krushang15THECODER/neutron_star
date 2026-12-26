"""Read-only dataset loaders for JSON, JSONL, CSV, and Parquet files.

Design principles:
- Raw input files are opened read-only and never modified.
- Loaded records are deep-frozen via ``freeze_value`` to guarantee immutability.
- No dataset-specific column names or schemas are assumed.
- Optional third-party dependencies (for Parquet) are imported lazily; if absent,
  an informative ``MissingDependencyError`` is raised without installing anything.
"""

from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from .models import (
    DatasetMetadata,
    LoadedDataset,
    MalformedRecordError,
    MissingDependencyError,
    UnsupportedFormatError,
    freeze_value,
)

SUPPORTED_FORMATS: frozenset[str] = frozenset({"json", "jsonl", "csv", "parquet"})

_EXTENSION_MAP: dict[str, str] = {
    ".json": "json",
    ".jsonl": "jsonl",
    ".csv": "csv",
    ".parquet": "parquet",
}


def compute_sha256(path: Path, chunk_size: int = 65536) -> str:
    """Compute the SHA-256 hex digest of a file opened in read-only binary mode."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def detect_format(path: Path, explicit_format: str | None = None) -> str:
    """Resolve and validate the input dataset format.

    Args:
        path: Path to the dataset file.
        explicit_format: Optional format override (``json``, ``jsonl``, ``csv``,
            or ``parquet``). Case-insensitive.

    Raises:
        UnsupportedFormatError: If the format cannot be recognized or is unsupported.
    """
    if explicit_format is not None:
        normalized = explicit_format.strip().lower().lstrip(".")
        if normalized not in SUPPORTED_FORMATS:
            raise UnsupportedFormatError(
                f"Unsupported format {explicit_format!r} for {path}. "
                f"Supported formats: {sorted(SUPPORTED_FORMATS)}."
            )
        return normalized

    ext = path.suffix.lower()
    if ext not in _EXTENSION_MAP:
        raise UnsupportedFormatError(
            f"Unsupported file extension {ext or '<none>'!r} for {path}. "
            f"Supported extensions: {sorted(_EXTENSION_MAP)}."
        )
    return _EXTENSION_MAP[ext]


def _require_file(path: str | Path) -> Path:
    resolved = Path(path)
    if not resolved.exists():
        raise FileNotFoundError(f"Dataset file not found: {resolved}")
    if not resolved.is_file():
        raise MalformedRecordError(f"Expected a file path, got non-file: {resolved}")
    return resolved


def _freeze_records(
    raw_records: list[Any],
    *,
    source: Path,
    context_label: str = "record",
) -> tuple[Mapping[str, Any], ...]:
    frozen: list[Mapping[str, Any]] = []
    for idx, item in enumerate(raw_records):
        if not isinstance(item, Mapping):
            raise MalformedRecordError(
                f"Invalid {context_label} at index {idx} in {source}: "
                f"expected a mapping/object, got {type(item).__name__}."
            )
        frozen.append(freeze_value(item))
    return tuple(frozen)


def _build_metadata(
    path: Path,
    file_format: str,
    record_count: int,
    *,
    encoding: str | None = None,
    declared_fields: tuple[str, ...] = (),
    records_key: str | None = None,
) -> DatasetMetadata:
    return DatasetMetadata(
        source_path=str(path),
        file_format=file_format,
        sha256=compute_sha256(path),
        record_count=record_count,
        file_size_bytes=path.stat().st_size,
        encoding=encoding,
        declared_fields=declared_fields,
        records_key=records_key,
    )


def load_json(
    path: str | Path,
    *,
    encoding: str = "utf-8",
    records_key: str | None = None,
) -> LoadedDataset:
    """Load records from a JSON file without modifying it.

    Accepted top-level structures:
    - A JSON array of objects (``[{...}, ...]``).
    - A JSON object containing an array of objects under the explicitly
      provided ``records_key`` (no key name is ever guessed).
    """
    file_path = _require_file(path)
    try:
        raw_text = file_path.read_text(encoding=encoding)
    except UnicodeDecodeError as exc:
        raise MalformedRecordError(
            f"Failed to decode JSON file {file_path} using encoding {encoding!r}: {exc}"
        ) from exc

    if not raw_text.strip():
        raise MalformedRecordError(
            f"JSON file {file_path} is empty or contains only whitespace."
        )

    try:
        payload = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise MalformedRecordError(
            f"Malformed JSON in {file_path} at line {exc.lineno}, column {exc.colno}: {exc.msg}"
        ) from exc

    if isinstance(payload, list):
        if records_key is not None:
            raise MalformedRecordError(
                f"records_key={records_key!r} was provided, but top-level JSON in "
                f"{file_path} is a list rather than an object."
            )
        raw_records = payload
    elif isinstance(payload, dict):
        if records_key is None:
            available_keys = sorted(payload.keys())
            raise MalformedRecordError(
                f"Top-level JSON in {file_path} is an object (keys: {available_keys}), "
                "not a list of records. Pass records_key explicitly to select the list field."
            )
        if records_key not in payload:
            raise MalformedRecordError(
                f"Configured records_key={records_key!r} not found in {file_path}. "
                f"Available top-level keys: {sorted(payload.keys())}."
            )
        container = payload[records_key]
        if not isinstance(container, list):
            raise MalformedRecordError(
                f"Value under records_key={records_key!r} in {file_path} must be a list, "
                f"got {type(container).__name__}."
            )
        raw_records = container
    else:
        raise MalformedRecordError(
            f"Top-level JSON in {file_path} must be a list of objects (or an object "
            f"with an explicit records_key), got {type(payload).__name__}."
        )

    records = _freeze_records(raw_records, source=file_path, context_label="JSON element")
    metadata = _build_metadata(
        file_path,
        "json",
        len(records),
        encoding=encoding,
        records_key=records_key,
    )
    return LoadedDataset(metadata=metadata, records=records)


def load_jsonl(
    path: str | Path,
    *,
    encoding: str = "utf-8",
) -> LoadedDataset:
    """Load records from a JSON Lines (`.jsonl`) file.

    Blank/whitespace-only lines are skipped. Empty files produce a valid
    empty dataset with zero records. Invalid lines raise ``MalformedRecordError``
    citing the exact 1-based line number.
    """
    file_path = _require_file(path)
    frozen_records: list[Mapping[str, Any]] = []

    try:
        with file_path.open("r", encoding=encoding) as handle:
            for line_no, raw_line in enumerate(handle, start=1):
                stripped = raw_line.strip()
                if not stripped:
                    continue
                try:
                    parsed = json.loads(stripped)
                except json.JSONDecodeError as exc:
                    raise MalformedRecordError(
                        f"Malformed JSONL in {file_path} at line {line_no}, "
                        f"column {exc.colno}: {exc.msg}"
                    ) from exc
                if not isinstance(parsed, dict):
                    raise MalformedRecordError(
                        f"Invalid JSONL record in {file_path} at line {line_no}: "
                        f"expected a JSON object, got {type(parsed).__name__}."
                    )
                frozen_records.append(freeze_value(parsed))
    except UnicodeDecodeError as exc:
        raise MalformedRecordError(
            f"Failed to decode JSONL file {file_path} using encoding {encoding!r}: {exc}"
        ) from exc

    records = tuple(frozen_records)
    metadata = _build_metadata(file_path, "jsonl", len(records), encoding=encoding)
    return LoadedDataset(metadata=metadata, records=records)


def load_csv(
    path: str | Path,
    *,
    encoding: str = "utf-8",
    delimiter: str = ",",
    strict_columns: bool = True,
) -> LoadedDataset:
    """Load records from a CSV file using the Python standard library.

    Empty files and header-only files yield valid empty datasets. When
    ``strict_columns`` is True (default), rows with fewer or more columns than
    the header raise ``MalformedRecordError`` with the 1-based CSV row number.
    """
    file_path = _require_file(path)
    frozen_records: list[Mapping[str, Any]] = []
    declared_fields: tuple[str, ...] = ()

    try:
        with file_path.open("r", encoding=encoding, newline="") as handle:
            reader = csv.DictReader(handle, delimiter=delimiter)
            if reader.fieldnames is None:
                metadata = _build_metadata(
                    file_path,
                    "csv",
                    0,
                    encoding=encoding,
                    declared_fields=(),
                )
                return LoadedDataset(metadata=metadata, records=())

            declared_fields = tuple(reader.fieldnames)
            for dup_name in _find_duplicate_headers(declared_fields):
                raise MalformedRecordError(
                    f"Duplicate CSV header {dup_name!r} found in {file_path}."
                )

            for row_no, row in enumerate(reader, start=2):
                if strict_columns and None in row:
                    raise MalformedRecordError(
                        f"Malformed CSV row {row_no} in {file_path}: "
                        f"found extra columns {row[None]!r} beyond header {declared_fields!r}."
                    )
                if strict_columns and any(value is None for value in row.values()):
                    missing_cols = [k for k, v in row.items() if v is None]
                    raise MalformedRecordError(
                        f"Malformed CSV row {row_no} in {file_path}: "
                        f"missing values for columns {missing_cols!r} "
                        f"(fewer fields than header)."
                    )
                cleaned = {k: v for k, v in row.items() if k is not None}
                frozen_records.append(freeze_value(cleaned))
    except UnicodeDecodeError as exc:
        raise MalformedRecordError(
            f"Failed to decode CSV file {file_path} using encoding {encoding!r}: {exc}"
        ) from exc
    except csv.Error as exc:
        raise MalformedRecordError(f"Malformed CSV in {file_path}: {exc}") from exc

    records = tuple(frozen_records)
    metadata = _build_metadata(
        file_path,
        "csv",
        len(records),
        encoding=encoding,
        declared_fields=declared_fields,
    )
    return LoadedDataset(metadata=metadata, records=records)


def _find_duplicate_headers(headers: tuple[str, ...]) -> list[str]:
    seen: set[str] = set()
    duplicates: list[str] = []
    for name in headers:
        if name in seen and name not in duplicates:
            duplicates.append(name)
        seen.add(name)
    return duplicates


def is_parquet_available() -> bool:
    """Return True if an optional Parquet backend (``pyarrow`` or ``pandas``) is installed."""
    return (
        importlib.util.find_spec("pyarrow") is not None
        or importlib.util.find_spec("pandas") is not None
    )


def load_parquet(path: str | Path) -> LoadedDataset:
    """Load records from a Parquet file using an already-installed backend.

    Prefers ``pyarrow`` and falls back to ``pandas``. Raises
    ``MissingDependencyError`` if neither package is available; never installs
    dependencies automatically.
    """
    file_path = _require_file(path)

    if importlib.util.find_spec("pyarrow") is not None:
        import pyarrow.parquet as pq  # type: ignore[import-not-found]

        try:
            table = pq.read_table(file_path)
            raw_records = table.to_pylist()
            declared_fields = tuple(table.column_names)
        except Exception as exc:
            raise MalformedRecordError(
                f"Failed to read Parquet file {file_path} with pyarrow: {exc}"
            ) from exc
    elif importlib.util.find_spec("pandas") is not None:
        import pandas as pd  # type: ignore[import-not-found]

        try:
            frame = pd.read_parquet(file_path)
            raw_records = frame.to_dict(orient="records")
            declared_fields = tuple(str(c) for c in frame.columns)
        except Exception as exc:
            raise MalformedRecordError(
                f"Failed to read Parquet file {file_path} with pandas: {exc}"
            ) from exc
    else:
        raise MissingDependencyError(
            f"Cannot load Parquet file {file_path}: neither 'pyarrow' nor 'pandas' "
            "is installed in the current environment. No packages were installed automatically."
        )

    records = _freeze_records(raw_records, source=file_path, context_label="Parquet row")
    metadata = _build_metadata(
        file_path,
        "parquet",
        len(records),
        declared_fields=declared_fields,
    )
    return LoadedDataset(metadata=metadata, records=records)


def load_dataset(
    path: str | Path,
    *,
    file_format: str | None = None,
    encoding: str = "utf-8",
    records_key: str | None = None,
    delimiter: str = ",",
    strict_columns: bool = True,
) -> LoadedDataset:
    """Unified read-only entrypoint for loading JSON, JSONL, CSV, or Parquet files."""
    file_path = _require_file(path)
    resolved_format = detect_format(file_path, explicit_format=file_format)

    if resolved_format == "json":
        return load_json(file_path, encoding=encoding, records_key=records_key)
    if resolved_format == "jsonl":
        return load_jsonl(file_path, encoding=encoding)
    if resolved_format == "csv":
        return load_csv(
            file_path,
            encoding=encoding,
            delimiter=delimiter,
            strict_columns=strict_columns,
        )
    if resolved_format == "parquet":
        return load_parquet(file_path)

    raise UnsupportedFormatError(f"Unsupported format: {resolved_format!r}")
