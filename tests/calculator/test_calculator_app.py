import unittest
import math
import logging
from pathlib import Path
import tempfile
import json

import src as calculator
from src import Calculator, History, Calculation, CalculatorApp
from tests.calculator.data import CalculatorAppData


class TestCalculatorApp(unittest.TestCase):
    """Verify interactive CalculatorApp CLI flows, memory state, and saved history."""

    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.data_path = Path(self.tmpdir.name) / "test_data.json"
        self.log_path = Path(self.tmpdir.name) / "test.log"

        # Remove existing handlers so __init__ re-creates them using our temp log file
        logger = logging.getLogger("calculator")
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
            handler.close()

        cases = CalculatorAppData()
        self.output_cases = cases.output_cases
        self.raised_cases = cases.raised_cases
        self.history_cases = cases.history_cases
        self.memory_cases = cases.memory_cases
        self.last_sub_cases = cases.last_sub_cases

    def tearDown(self):
        self.tmpdir.cleanup()

    def _fresh_app(self) -> CalculatorApp:
        """Create a new app on a clean data file."""
        if self.data_path.exists():
            self.data_path.unlink()
        return CalculatorApp(data_file=self.data_path, log_file=self.log_path)

    def _run(self, cmd: str) -> str:
        """Run one command and capture its logged output as a single string."""
        with self.assertLogs(logger=self.app.logger, level="INFO") as cm:
            self.app.handle_command(cmd)
        return "\n".join(record.getMessage() for record in cm.records)

    def test_output(self):
        for cmd, expected in self.output_cases.items():
            with self.subTest(cmd=cmd):
                self.app = self._fresh_app()
                self.assertEqual(self._run(cmd), expected)

    def test_raises(self):
        for cmd, exc in self.raised_cases.items():
            with self.subTest(cmd=cmd):
                self.app = self._fresh_app()
                with self.assertRaises(exc):
                    self._run(cmd)

    def test_history_accumulates(self):
        for commands, expected_len in self.history_cases:
            with self.subTest(commands=commands):
                self.app = self._fresh_app()
                for cmd in commands:
                    self._run(cmd)
                self.assertEqual(len(self.app.history), expected_len)

    def test_memory_flow(self):
        for commands, expected in self.memory_cases:
            with self.subTest(commands=commands):
                self.app = self._fresh_app()
                for cmd in commands:
                    self._run(cmd)
                self.assertEqual(self.app.memory, expected)

    def test_last_substitution(self):
        for commands, expected in self.last_sub_cases:
            with self.subTest(commands=commands):
                self.app = self._fresh_app()
                for cmd in commands:
                    self._run(cmd)
                self.assertEqual(self.app.history.last_result(), expected)

    def test_exit_sets_running_false(self):
        for cmd in ["exit", "quit", "EXIT", "QUIT"]:
            with self.subTest(cmd=cmd):
                self.app = self._fresh_app()
                self.assertTrue(self.app.running)
                self._run(cmd)
                self.assertFalse(self.app.running)

    def test_saves_to_disk(self):
        self.app = self._fresh_app()
        self.assertFalse(self.data_path.exists())
        self._run("add 4 5")
        self.assertTrue(self.data_path.exists())
        with open(self.data_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(len(data["history"]), 1)
        self.assertEqual(data["history"][0]["operands"], [4, 5])


if __name__ == "__main__":
    unittest.main()