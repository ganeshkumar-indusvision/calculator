"""Calculator app helpers and shared imports."""

import readline

from src.apps.calculatorapp.apphandler import (
    CalculatorAppHandler,
    OperandParser,
)
from src.apps.calculatorapp.helper import (
    AppRunner,
    Data,
    HistoryHelper,
)
from src.config import DATA_FILE, LOG_FILE
from src.core.calculator import Calculator
from src.core.history import History


class CalculatorAppBase(
    AppRunner,
    OperandParser,
    CalculatorAppHandler,
    HistoryHelper,
    Data,
):
    """Combined flat mixin base for CalculatorApp."""


__all__ = [
    "AppRunner",
    "Calculator",
    "CalculatorAppBase",
    "CalculatorAppHandler",
    "DATA_FILE",
    "Data",
    "History",
    "HistoryHelper",
    "LOG_FILE",
    "OperandParser",
    "readline",
]
