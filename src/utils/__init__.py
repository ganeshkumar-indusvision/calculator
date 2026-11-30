"""Formatting, logging, CLI, and atomic file-write utilities."""

import argparse
import json
import logging
import os
import threading
from pathlib import Path

from src.config import DEFAULT_DIGIT_LIMIT
from src.core import ScientificCalculator
from src.utils.cli import build_parser, default_worker_count, positive_int
from src.utils.formatting import ResultFormatter, Utils
from src.utils.logging_setup import (
    JsonFormatter,
    configure_app_logger,
    configure_worker_logger,
)
from src.utils.writer import JsonFileWriter

__all__ = [
    "DEFAULT_DIGIT_LIMIT",
    "JsonFileWriter",
    "JsonFormatter",
    "Path",
    "ResultFormatter",
    "ScientificCalculator",
    "Utils",
    "argparse",
    "build_parser",
    "configure_app_logger",
    "configure_worker_logger",
    "default_worker_count",
    "json",
    "logging",
    "os",
    "positive_int",
    "threading",
]
