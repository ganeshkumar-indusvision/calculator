"""Shared imports and fixtures for the task runner test package."""

import json
import logging
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from src import (
    DEFAULT_DIGIT_LIMIT,
    History,
    Job,
    JobManager,
    JobNotFoundError,
    JobState,
    ScaledCalculatorApp,
    ScientificCalculator,
    Utils,
    Worker,
)
from src.launcher import main
from src.utils import build_parser, default_worker_count
from tests.task_runner.data import (
    JobManagerData,
    ScientificCalculatorData,
    UtilsData,
)

__all__ = [
    "DEFAULT_DIGIT_LIMIT",
    "History",
    "Job",
    "JobManager",
    "JobManagerData",
    "JobNotFoundError",
    "JobState",
    "Path",
    "ScaledCalculatorApp",
    "ScientificCalculator",
    "ScientificCalculatorData",
    "Utils",
    "UtilsData",
    "Worker",
    "build_parser",
    "default_worker_count",
    "json",
    "logging",
    "main",
    "patch",
    "tempfile",
    "threading",
    "unittest",
]
