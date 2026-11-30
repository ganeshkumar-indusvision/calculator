"""Job manager helpers and shared imports."""

import json
import logging
import os
import queue
import threading
import time
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

from src.config import JOBS_FILE
from src.core import ScientificCalculator
from src.history import Calculation, History
from src.jobs.jobhelper.errors import InvalidJobError, JobNotFoundError
from src.jobs.jobhelper.jobhelper import JobHelper
from src.jobs.jobhelper.models import Job, JobState
from src.jobs.jobhelper.views import JobViews
from src.utils import AtomicWriter, Utils, configure_worker_logger


class JobManagerBase(JobHelper, JobViews):
    """Combined flat mixin base for JobManager."""


__all__ = [
    "JOBS_FILE",
    "AtomicWriter",
    "Calculation",
    "Enum",
    "History",
    "InvalidJobError",
    "Job",
    "JobHelper",
    "JobManagerBase",
    "JobNotFoundError",
    "JobState",
    "JobViews",
    "Path",
    "ScientificCalculator",
    "Utils",
    "configure_worker_logger",
    "dataclass",
    "json",
    "logging",
    "os",
    "queue",
    "threading",
    "time",
]
