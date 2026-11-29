"""Task runner app helpers and shared imports."""

from src.apps.calculator_app import CalculatorApp
from src.apps.runnerhelper.apphandler import RunnerHelper
from src.apps.runnerhelper.helper import BatchSubmission, RunnerAppHelper
from src.config import NUM_WORKERS
from src.core.calculator import Calculator
from src.core.scientific import ScientificCalculator
from src.jobs.jobhelper import JobManager
from src.utils.formatting import Utils
from src.worker import Worker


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
