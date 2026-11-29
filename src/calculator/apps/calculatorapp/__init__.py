"""Calculator app helpers and shared imports."""

import readline

from src.calculator.apps.calculatorapp.apphandler import (
    CalculatorAppHandler,
    OperandParser,
)
from src.calculator.apps.calculatorapp.helper import (
    AppRunner,
    Data,
    HistoryHelper,
)
from src.calculator.config import DATA_FILE, LOG_FILE
from src.calculator.core.calculator import Calculator
from src.calculator.core.history import History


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
