"""Unit tests for the reusable dataset ingestion framework.

All tests run strictly on tiny synthetic files created inside temporary
directories via ``tempfile.TemporaryDirectory``. No real datasets are accessed.
"""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from src.data import (
    FieldMapping,
    FieldMappingError,
    MalformedRecordError,
    MissingDependencyError,
    UnsupportedFormatError,
    apply_field_mapping,
    detect_duplicates,
    detect_missing_values,
    format_summary_text,
    inspect_schema,
    is_parquet_available,
    load_csv,
    load_dataset,
    load_json,
    load_jsonl,
    load_parquet,
    summarize_dataset,
    summary_to_dict,
    validate_dataset,
    write_summary_json,
)


class DatasetIngestionTests(unittest.TestCase):
    """Tests covering loading, immutability, mapping, validation, and reporting."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp_dir = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _write(self, name: str, content: str) -> Path:
        path = self.tmp_dir / name
        path.write_text(content, encoding="utf-8")
        return path

    # --- Successful loading tests ---

    def test_load_json_array_and_immutability(self) -> None:
        path = self._write(
            "sample.json",
            json.dumps(
                [
                    {"rec_id": "a-1", "body": "alpha", "meta": {"tag": "x"}},
                    {"rec_id": "a-2", "body": "beta", "meta": {"tag": "y"}},
                ]
            ),
        )
        original_bytes = path.read_bytes()

        dataset = load_dataset(path)
        self.assertEqual(dataset.metadata.file_format, "json")
        self.assertEqual(len(dataset), 2)
        self.assertEqual(dataset.records[0]["rec_id"], "a-1")
        self.assertEqual(len(dataset.metadata.sha256), 64)

        # Raw records must be immutable in memory.
        with self.assertRaises(TypeError):
            dataset.records[0]["body"] = "mutated"  # type: ignore[index]
        with self.assertRaises(TypeError):
            dataset.records[0]["meta"]["tag"] = "mutated"  # type: ignore[index]

        # Raw file must remain byte-for-byte identical.
        self.assertEqual(path.read_bytes(), original_bytes)

    def test_load_json_object_with_explicit_records_key(self) -> None:
        path = self._write(
            "wrapped.json",
            json.dumps({"items": [{"k": 1}, {"k": 2}], "version": "1.0"}),
        )
        dataset = load_json(path, records_key="items")
        self.assertEqual(len(dataset), 2)
        self.assertEqual(dataset.metadata.records_key, "items")

    def test_load_jsonl_skips_blank_lines(self) -> None:
        path = self._write(
            "sample.jsonl",
            '\n{"id": "1", "val": "one"}\n\n   \n{"id": "2", "val": "two"}\n',
        )
        dataset = load_dataset(path)
        self.assertEqual(dataset.metadata.file_format, "jsonl")
        self.assertEqual(len(dataset), 2)
        self.assertEqual(dataset.records[1]["id"], "2")

    def test_load_csv_standard(self) -> None:
        path = self._write(
            "sample.csv",
            "uid,note,count\nr1,hello,10\nr2,world,0\n",
        )
        dataset = load_dataset(path)
        self.assertEqual(dataset.metadata.file_format, "csv")
        self.assertEqual(dataset.metadata.declared_fields, ("uid", "note", "count"))
        self.assertEqual(len(dataset), 2)
        self.assertEqual(dataset.records[0]["uid"], "r1")

    def test_load_parquet_missing_dependency_error_or_roundtrip(self) -> None:
        fake_path = self.tmp_dir / "sample.parquet"
        if is_parquet_available():
            self.skipTest(
                "Optional Parquet backend is installed; roundtrip requires explicit fixture."
            )
        fake_path.write_bytes(b"placeholder")
        with self.assertRaises(MissingDependencyError) as ctx:
            load_parquet(fake_path)
        self.assertIn("pyarrow", str(ctx.exception))
        self.assertIn("pandas", str(ctx.exception))

    @unittest.skipUnless(
        is_parquet_available(),
        "Skipped Parquet loading test: neither 'pyarrow' nor 'pandas' is installed in .venv.",
    )
    def test_load_parquet_success(self) -> None:
        import pyarrow as pa  # type: ignore[import-not-found]
        import pyarrow.parquet as pq  # type: ignore[import-not-found]

        path = self.tmp_dir / "real_synthetic.parquet"
        table = pa.table({"uid": ["p1", "p2"], "score": [1, 2]})
        pq.write_table(table, path)

        dataset = load_dataset(path)
        self.assertEqual(dataset.metadata.file_format, "parquet")
        self.assertEqual(len(dataset), 2)
        self.assertEqual(dataset.records[0]["uid"], "p1")

    # --- Error handling tests ---

    def test_missing_file_errors(self) -> None:
        missing = self.tmp_dir / "does_not_exist.jsonl"
        with self.assertRaises(FileNotFoundError):
            load_dataset(missing)
        with self.assertRaises(FileNotFoundError):
            load_json(missing)
        with self.assertRaises(FileNotFoundError):
            load_jsonl(missing)
        with self.assertRaises(FileNotFoundError):
            load_csv(missing)

    def test_unsupported_format_error(self) -> None:
        path = self._write("sample.xml", "<root/>")
        with self.assertRaises(UnsupportedFormatError):
            load_dataset(path)
        with self.assertRaises(UnsupportedFormatError):
            load_dataset(path, file_format="yaml")

    def test_malformed_json_errors(self) -> None:
        bad_syntax = self._write("bad.json", "{not valid json")
        with self.assertRaises(MalformedRecordError) as ctx1:
            load_json(bad_syntax)
        self.assertIn("line 1", str(ctx1.exception))

        empty_json = self._write("empty.json", "   \n")
        with self.assertRaises(MalformedRecordError):
            load_json(empty_json)

        dict_no_key = self._write("obj.json", json.dumps({"a": [1, 2]}))
        with self.assertRaises(MalformedRecordError) as ctx2:
            load_json(dict_no_key)
        self.assertIn("records_key", str(ctx2.exception))

        bad_elem = self._write("bad_elem.json", json.dumps([{"ok": 1}, "not-an-object"]))
        with self.assertRaises(MalformedRecordError) as ctx3:
            load_json(bad_elem)
        self.assertIn("index 1", str(ctx3.exception))

    def test_malformed_jsonl_errors_cite_line_number(self) -> None:
        bad_line = self._write(
            "bad.jsonl",
            '{"id": "1"}\n{broken json\n{"id": "3"}\n',
        )
        with self.assertRaises(MalformedRecordError) as ctx1:
            load_jsonl(bad_line)
        self.assertIn("line 2", str(ctx1.exception))

        non_obj = self._write(
            "nonobj.jsonl",
            '{"id": "1"}\n[1, 2, 3]\n',
        )
        with self.assertRaises(MalformedRecordError) as ctx2:
            load_jsonl(non_obj)
        self.assertIn("line 2", str(ctx2.exception))

    def test_malformed_csv_column_mismatch(self) -> None:
        extra_col = self._write("extra.csv", "a,b\n1,2,3\n")
        with self.assertRaises(MalformedRecordError) as ctx1:
            load_csv(extra_col)
        self.assertIn("row 2", str(ctx1.exception))

        short_row = self._write("short.csv", "a,b\n1\n")
        with self.assertRaises(MalformedRecordError) as ctx2:
            load_csv(short_row)
        self.assertIn("row 2", str(ctx2.exception))

        dup_header = self._write("dup.csv", "a,a\n1,2\n")
        with self.assertRaises(MalformedRecordError):
            load_csv(dup_header)

    # --- Empty dataset tests ---

    def test_empty_datasets(self) -> None:
        empty_json = self._write("empty_arr.json", "[]")
        empty_jsonl = self._write("empty.jsonl", "\n   \n")
        empty_csv = self._write("empty.csv", "")
        header_only_csv = self._write("header_only.csv", "col_a,col_b\n")

        for path in (empty_json, empty_jsonl, empty_csv, header_only_csv):
            ds = load_dataset(path)
            self.assertEqual(len(ds), 0)
            validation = validate_dataset(ds)
            self.assertTrue(validation.is_empty)
            self.assertEqual(validation.missing_values.total_missing_cells, 0)
            self.assertEqual(validation.duplicates.exact_duplicate_extra_rows, 0)

        header_ds = load_csv(header_only_csv)
        schema = inspect_schema(header_ds)
        self.assertEqual(schema.field_count, 2)
        self.assertEqual([f.name for f in schema.fields], ["col_a", "col_b"])

    # --- Validation, duplicates, missing values & schema tests ---

    def test_duplicate_detection_full_subset_and_id(self) -> None:
        path = self._write(
            "dups.jsonl",
            "\n".join(
                [
                    json.dumps({"uid": "1", "txt": "dup", "nested": {"a": 1, "b": 2}}),
                    json.dumps({"nested": {"b": 2, "a": 1}, "txt": "dup", "uid": "1"}),
                    json.dumps({"uid": "2", "txt": "dup", "nested": {"a": 3, "b": 4}}),
                    json.dumps({"uid": "2", "txt": "unique", "nested": {"a": 5, "b": 6}}),
                ]
            ),
        )
        ds = load_dataset(path)
        report = detect_duplicates(ds, subset=("txt",), source_id_field="uid")

        self.assertEqual(len(report.exact_duplicate_groups), 1)
        self.assertEqual(report.exact_duplicate_groups[0].indices, (0, 1))
        self.assertEqual(report.exact_duplicate_extra_rows, 1)

        self.assertEqual(len(report.subset_duplicate_groups), 1)
        self.assertEqual(report.subset_duplicate_groups[0].indices, (0, 1, 2))
        self.assertEqual(report.subset_duplicate_extra_rows, 2)

        self.assertEqual(len(report.source_id_duplicate_groups), 2)
        self.assertEqual(report.source_id_duplicate_extra_rows, 2)

    def test_missing_value_detection(self) -> None:
        path = self._write(
            "missing.jsonl",
            "\n".join(
                [
                    json.dumps({"k": "v1", "opt": None, "flag": False, "num": 0}),
                    json.dumps({"k": "   ", "num": 5}),
                    json.dumps({"k": "N/A", "opt": "present", "flag": True, "num": 7}),
                ]
            ),
        )
        ds = load_dataset(path)
        report = detect_missing_values(ds, extra_missing_tokens=("N/A",))
        by_name = {f.name: f for f in report.fields_with_missing}

        self.assertIn("k", by_name)
        self.assertEqual(by_name["k"].empty_string_count, 1)
        self.assertEqual(by_name["k"].token_match_count, 1)
        self.assertEqual(by_name["k"].total_missing, 2)

        self.assertIn("opt", by_name)
        self.assertEqual(by_name["opt"].null_count, 1)
        self.assertEqual(by_name["opt"].absent_count, 1)

        self.assertIn("flag", by_name)
        self.assertEqual(by_name["flag"].absent_count, 1)
        self.assertEqual(by_name["flag"].total_missing, 1)

        # Numeric 0 must NOT be flagged as missing.
        self.assertNotIn("num", by_name)

    def test_schema_inspection_generic_and_mixed_types(self) -> None:
        path = self._write(
            "schema.jsonl",
            "\n".join(
                [
                    json.dumps({"alpha": "x", "beta": 1, "gamma": True}),
                    json.dumps({"alpha": "y", "beta": "two", "delta": None}),
                ]
            ),
        )
        ds = load_dataset(path)
        schema = inspect_schema(ds)
        by_name = {f.name: f for f in schema.fields}

        self.assertEqual(schema.total_records, 2)
        self.assertEqual(schema.field_count, 4)
        self.assertTrue(by_name["beta"].has_mixed_types)
        self.assertEqual(by_name["beta"].observed_types, ("int", "str"))
        self.assertEqual(by_name["gamma"].observed_types, ("bool",))
        self.assertFalse(by_name["gamma"].has_mixed_types)
        self.assertEqual(by_name["delta"].observed_types, ("null",))
        self.assertEqual(by_name["delta"].absent_count, 1)

    # --- Mapping & ID preservation tests ---

    def test_field_mapping_preserves_source_id_and_original(self) -> None:
        path = self._write(
            "map.json",
            json.dumps(
                [
                    {"orig_id": "src-101", "raw_text": "hello", "extra": 42},
                    {"orig_id": "src-102", "raw_text": "world", "extra": 99},
                ]
            ),
        )
        ds = load_dataset(path)
        mapping = FieldMapping(
            field_map={"content": "raw_text"},
            source_id_field="orig_id",
            keep_unmapped=True,
        )
        mapped = apply_field_mapping(ds, mapping)

        self.assertEqual(len(mapped), 2)
        self.assertEqual(mapped[0].source_id, "src-101")
        self.assertEqual(mapped[0].source_id_field, "orig_id")
        self.assertEqual(mapped[0].mapped["content"], "hello")
        self.assertEqual(mapped[0].mapped["extra"], 42)
        self.assertEqual(mapped[0].original["raw_text"], "hello")
        self.assertEqual(mapped[0].original["orig_id"], "src-101")

        # Strict mode rejects missing configured fields.
        bad_mapping = FieldMapping(field_map={"content": "nonexistent_col"})
        with self.assertRaises(FieldMappingError):
            apply_field_mapping(ds, bad_mapping, strict=True)

        # Non-strict mode fills missing mapped field with None while keeping original.
        lenient = apply_field_mapping(ds, bad_mapping, strict=False)
        self.assertIsNone(lenient[0].mapped["content"])
        self.assertEqual(lenient[0].original["orig_id"], "src-101")

    # --- Reporting tests ---

    def test_reporting_text_and_json_roundtrip(self) -> None:
        path = self._write(
            "report.jsonl",
            '\n{"id": "1", "txt": "abc"}\n{"id": "2", "txt": "abcdef"}\n',
        )
        ds = load_dataset(path)
        summary = summarize_dataset(ds, source_id_field="id")
        text = format_summary_text(summary)
        self.assertIn("Records: 2", text)
        self.assertIn("txt: n=2, min=3, mean=4.5, max=6", text)

        out_path = self.tmp_dir / "nested" / "summary.json"
        write_summary_json(summary, out_path)
        loaded_report = json.loads(out_path.read_text(encoding="utf-8"))
        self.assertEqual(loaded_report, summary_to_dict(summary))
        self.assertEqual(loaded_report["metadata"]["record_count"], 2)

        # Reporting must refuse to overwrite the raw input file.
        with self.assertRaises(ValueError):
            write_summary_json(summary, path)


if __name__ == "__main__":
    unittest.main()
