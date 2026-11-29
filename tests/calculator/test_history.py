import json
import tempfile
import unittest
from pathlib import Path

from src import Calculation, History
from tests.calculator.data import HistoryData


class TestHistory(unittest.TestCase):
    """Verify History entry tracking, statistics, clearing, and JSON persistence."""

    def setUp(self):
        cases = HistoryData()
        self.last_result_cases = cases.last_result_cases
        self.stats_cases       = cases.stats_cases
        self.len_cases         = cases.len_cases
        self.str_cases         = cases.str_cases
        self.save_load_cases   = cases.save_load_cases
        self.bad_json_cases    = cases.bad_json_cases
        self.clear_cases       = cases.clear_cases
        self.missing_file_name = cases.missing_file_name
        self.data_file_name    = cases.data_file_name

    def _build(self, entries: list[Calculation]) -> History:
        h = History()
        for c in entries:
            h.add(c)
        return h

    def test_last_result(self):
        for entries, expected in self.last_result_cases:
            with self.subTest(entries=entries):
                self.assertEqual(self._build(entries).last_result(), expected)

    def test_stats(self):
        for entries, expected in self.stats_cases:
            with self.subTest(entries=entries):
                self.assertEqual(self._build(entries).stats(), expected)

    def test_len(self):
        for entries, expected in self.len_cases:
            with self.subTest(entries=entries):
                self.assertEqual(len(self._build(entries)), expected)

    def test_str(self):
        for entries, expected in self.str_cases:
            with self.subTest(entries=entries):
                self.assertEqual(str(self._build(entries)), expected)

    def test_clear(self):
        for entries in self.clear_cases:
            with self.subTest(entries=entries):
                h = self._build(entries)
                h.clear()
                self.assertEqual(len(h), 0)
                self.assertIsNone(h.last_result())

    def test_save_load_roundtrip(self):
        for entries, memory in self.save_load_cases:
            with self.subTest(entries=entries, memory=memory):
                with tempfile.TemporaryDirectory() as tmp:
                    path = Path(tmp) / self.data_file_name
                    h = self._build(entries)
                    h.save(path, memory)
                    h2 = History()
                    loaded_mem = h2.load(path)
                    self.assertEqual(loaded_mem, memory)
                    self.assertEqual(str(h2), str(h))
                    for entry in h2._entries:
                        self.assertIsInstance(entry.operands, tuple)

    def test_load_missing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / self.missing_file_name
            h = History()
            self.assertIsNone(h.load(path))
            self.assertEqual(len(h), 0)

    def test_load_bad_json(self):
        for bad_content in self.bad_json_cases:
            with self.subTest(bad=bad_content):
                with tempfile.TemporaryDirectory() as tmp:
                    path = Path(tmp) / self.data_file_name
                    path.write_text(bad_content, encoding="utf-8")
                    h = History()
                    self.assertIsNone(h.load(path))
                    self.assertEqual(len(h), 0)
                    self.assertTrue(path.with_name(path.name + ".bak").exists())
                    self.assertFalse(path.exists())
