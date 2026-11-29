"""Interactive calculator application."""

import readline

from src.calculator.apps.calculatorapp import (
    AppRunner,
    CalculatorAppHandler,
    CalculatorHooks,
    Data,
    HistoryHelper,
    OperandParser,
)
from src.calculator.config import DATA_FILE, LOG_FILE
from src.calculator.core.history import History


class CalculatorApp(
    CalculatorHooks,
    AppRunner,
    OperandParser,
    CalculatorAppHandler,
    HistoryHelper,
    Data,
):
    """Reads commands from the user and prints results."""

    def __init__(self, data_file=None, log_file=None) -> None:
        """Set up the calculator, history, memory, and command tables."""
        self.calculator = self._make_calculator()
        self.data_file = data_file if data_file is not None else DATA_FILE
        self.log_file = log_file if log_file is not None else LOG_FILE
        self.history = History()
        self.memory = None
        self.running = True
        super().__init__()
        self._calculator_logger_init()
        self._load_history()
