"""Interactive calculator application."""

import readline

from src.calculator.apps.calculatorapp.apphandler import CalculatorAppHandler
from src.calculator.apps.calculatorapp.history import HistoryHelper
from src.calculator.apps.calculatorapp.data import Data
from src.calculator.apps.calculatorapp.make_calculator import MakeCalculator
from src.calculator.apps.calculatorapp.commands import CALCULATOR_COMMANDS
from src.calculator.apps.calculatorapp.parsing import OperandParser
from src.calculator.core.history import History
from src.calculator.core.models import Calculation
from src.calculator.core.calculator import Calculator
from src.calculator.config import DATA_FILE, LOG_FILE
from src.calculator.utils.logging_setup import configure_app_logger


class CalculatorApp(OperandParser, CalculatorAppHandler, HistoryHelper, Data, MakeCalculator):
    """Reads commands from the user and prints results."""

    def __init__(self, data_file=None, log_file=None) -> None:
        """Set up the calculator, history, memory, and command tables."""
        self.calculator = self._make_calculator()
        self.data_file = data_file if data_file is not None else DATA_FILE
        self.log_file = log_file if log_file is not None else LOG_FILE
        self.history = History()
        self.memory = None
        self.running = True
        self.command_info: dict[str, tuple[int, str, str]] = dict(CALCULATOR_COMMANDS)
        self.app_handlers = self.build_app_handlers()
        self._calculator_logger_init()
        self._load_history()

    def _display_result(self,op, operands, result):
        """Print one calculation result.
        Input: `op`, `operands`, `result`.
        Output: logs the result; returns None.
        """
        self.logger.debug(f"{op} {operands} {result}")
        self.logger.info("%s", result)

    def handle_command(self, command: str) -> None:
        """Parse and execute a single command."""
        if not command:
            self.app_handlers["help"]()
            return

        tokens = tuple(command.split())
        if not self._validate_input(tokens):
            return

        self._process_command(tokens)


    def _process_command(self, tokens: tuple) -> None:
        """Process a validated command."""
        op = tokens[0].lower()
        args = tokens[1:]

        # help accepts 0 or 1 argument (help / help <command>). Since
        # command_info says 0, handle it before the generic arg-count check.
        if op == "help":
            if len(args) > 1:
                self.logger.warning("help takes 0 or 1 arguments")
                return
            self.app_handlers["help"](args[0].lower() if args else None)
            return

        expected = self.command_info[op][0]

        # Check argument count against command_info
        if len(args) != expected:
            if expected == 0:
                self.logger.warning(f"{op} takes no arguments")
            else:
                suffix = "number" if expected == 1 else "numbers"
                self.logger.warning(f"{op} needs {expected} {suffix}")
            return

        # Non-arithmetic commands: help, history, stats, clear,
        # ms, mr, mc, exit, quit
        if op in self.app_handlers:
            self.app_handlers[op]()
            return

        # Arithmetic commands
        converted = self._convert_args(args)
        if converted is None:
            return

        # Execute calculation.
        result = self.calculator.calculate(op, *converted)

        # I changed result to differetn fromate for reporting to user so i want to isolate someparts.
        self._display_result(op, converted, result)
        self._record_result(op, converted, result)

    def run(self) -> None:
        """Run the interactive input loop."""
        self.logger.info("Python Calculator — type 'help' for commands")
        try:
            while self.running:
                try:
                    command = input("> ").strip()
                    self.handle_command(command)
                except ValueError as e:
                    self.logger.warning("%s", e)
                    continue
                except ZeroDivisionError as e:
                    self.logger.warning("%s", e)
                    continue
        except (KeyboardInterrupt, EOFError):
            self._exit()
