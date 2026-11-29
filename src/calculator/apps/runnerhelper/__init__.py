"""Task runner app helpers and shared imports."""

from src.calculator.apps.calculator_app import CalculatorApp
from src.calculator.apps.runnerhelper.apphandler import (
    BatchSubmission,
    RunnerHelper,
)
from src.calculator.apps.runnerhelper.helper import RunnerAppHelper
from src.calculator.config import NUM_WORKERS
from src.calculator.core.calculator import Calculator
from src.calculator.core.scientific import ScientificCalculator
from src.calculator.jobs.jobhelper import JobManager
from src.calculator.utils.formatting import Utils
from src.calculator.worker import Worker


class RunnerAppBase(
    RunnerAppHelper,
    RunnerHelper,
    BatchSubmission,
):
    """Combined flat mixin base for TaskRunnerApp."""


__all__ = [
    "BatchSubmission",
    "Calculator",
    "CalculatorApp",
    "JobManager",
    "NUM_WORKERS",
    "RunnerAppBase",
    "RunnerAppHelper",
    "RunnerHelper",
    "ScientificCalculator",
    "Utils",
    "Worker",
]
