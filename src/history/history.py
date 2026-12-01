"""Calculation history with JSON persistence."""

import json
import threading
from collections import namedtuple
from pathlib import Path

from src.utils import JsonFileWriter

Calculation = namedtuple("Calculation", ["op", "operands", "result"])


class History:
    """Stores past calculations in order."""

    def __init__(self) -> None:
        """Start with an empty entry list, reentrant lock, and atomic writer.
        Input: none.
        Output: sets `_entries`, `_lock`, and `_writer`; returns None.
        """
        self._entries: list[Calculation] = []
        self._lock= threading.RLock()
        self._writer = JsonFileWriter()

    def add(self, calc: Calculation) -> None:
        """Append a calculation with immutable operand tuple.
        Input: `calc` Calculation entry.
        Output: appends to `_entries`; returns None.
        """
        with self._lock:
            entry = Calculation(calc.op, tuple(calc.operands), calc.result)
            self._entries.append(entry)

    def last_result(self) -> int | float | None:
        """Return the most recent calculation result.
        Input: none.
        Output: latest result value, or None if empty.
        """
        with self._lock:
            if not self._entries:
                return None
            return self._entries[-1].result

    def stats(self) -> dict:
        """Compute summary statistics over all stored results.
        Input: none.
        Output: dict with `count`, `min`, `max`, and `average`.
        """
        with self._lock:
            results = [entry.result for entry in self._entries]
            if not results:
                return {"count": 0, "min": None, "max": None, "average": None}
            return {
            "count": len(results),
            "min": min(results),
            "max": max(results),
            "average": sum(results) / len(results),
            }

    def save(self, path: Path, memory: float | None) -> None:
        """Write history and memory atomically to a JSON file.
        Input: `path` target file, `memory` stored value.
        Output: persists JSON to `path`; returns None.
        """
        with self._lock:
            data = {
                "memory": memory,
                # JSON has no tuple type, so operand tuples are converted to
                # lists here. load() converts them back to tuples.
                "history": [
                    {"op": c.op, "operands": list(c.operands), "result": c.result}
                    for c in self._entries
                ],
            }
            self._writer.write_json(path, data)

    def load(self, path: Path, on_warning: object = None) -> int | float | None:
        """Load history and memory from JSON, quarantining bad files.
        Input: `path` JSON file, `on_warning` optional callback.
        Output: saved memory value, or None if missing/invalid.
        """
        with self._lock:
            if not path.exists():
                return None
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if not isinstance(data, dict):
                    raise TypeError("Top-level JSON must be an object")
                entries = [
                    Calculation(item["op"], tuple(item["operands"]), item["result"])
                    for item in data.get("history", [])
                ]
                memory = data.get("memory")
            except (json.JSONDecodeError, OSError, KeyError, TypeError, AttributeError, ValueError):
                backup = path.with_name(path.name + ".bak")
                try:
                    path.rename(backup)
                    msg = f"Warning: {path} was invalid. Renamed to {backup.name}."
                except OSError:
                    msg = f"Warning: could not read {path}. Starting empty."
                if callable(on_warning):
                    on_warning(msg)
                self._entries = []
                return None

            self._entries = entries
            return memory
    def clear(self) -> None:
        """Remove all stored entries from history.
        Input: none.
        Output: resets `_entries` to empty list; returns None.
        """
        with self._lock:
            self._entries = []

    def __len__(self) -> int:
        """Return total count of stored calculations.
        Input: none.
        Output: integer entry count.
        """
        with self._lock:
            return len(self._entries)

    def __str__(self) -> str:
        """Format all history entries as numbered lines.
        Input: none.
        Output: multi-line string or 'No calculations yet'.
        """
        with self._lock:
            if not self._entries:
                return "No calculations yet"
            return "\n".join(
                f"{i}. {op} {operands} = {result}"
                for i, (op, operands, result) in enumerate(self._entries, start=1)
            )
