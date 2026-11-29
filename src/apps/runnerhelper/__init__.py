"""Task runner app helpers and shared imports."""

from src.apps.calculator_app import CalculatorApp
from src.apps.runnerhelper.apphandler import RunnerAppHandler
from src.apps.runnerhelper.helper import RunnerAppHelper
from src.apps.runnerhelper.jobhandler import JobHandler
from src.config import NUM_WORKERS
from src.core import Calculator, ScientificCalculator
from src.jobs import JobManager
from src.utils import Utils
from src.worker import Worker


class RunnerAppBase(
    RunnerAppHelper,
    RunnerAppHandler,
    JobHandler,
):
    """Combined flat mixin base for ScaledCalculatorApp."""


__all__ = [
    "Calculator",
    "CalculatorApp",
    "JobHandler",
    "JobManager",
    "NUM_WORKERS",
    "RunnerAppBase",
    "RunnerAppHandler",
    "RunnerAppHelper",
    "ScientificCalculator",
    "Utils",
    "Worker",
]
