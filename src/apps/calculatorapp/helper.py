"""Calculator app foundation, operand parsing, and command loop."""

from collections.abc import Callable
from decimal import Decimal, InvalidOperation

from src.config import DATA_FILE, LOG_FILE
from src.core import Calculator
from src.history import History
from src.utils import configure_app_logger


class AppFoundation:
    """Own shared app state and declare the members the command loop uses."""

    calculator: Calculator
    command_info: dict[str, tuple[int, str, str]]
    app_handlers: dict[str, Callable]

    def __init__(self, data_file=None, log_file=None) -> None:
        self.calculator = self._make_calculator()
        self.data_file = data_file if data_file is not None else DATA_FILE
        self.log_file = log_file if log_file is not None else LOG_FILE
        self.history = History()
        self.memory = None
        self.running = True
        self._calculator_logger_init()
        self._load_history()

    def _make_calculator(self) -> Calculator:
        """Return the calculator instance; implemented by the concrete app."""
        raise NotImplementedError

    def _display_result(self, op, operands, result) -> None:
        """Report a result; implemented by the concrete app."""
        raise NotImplementedError

    def _record_result(self, op, operands, result) -> None:
        """Persist a result; implemented by the concrete app."""
        raise NotImplementedError

    def handle_command(self, command: str) -> None:
        """Handle one command; implemented by the concrete app."""
        raise NotImplementedError

    def _exit(self) -> None:
        """Stop the app; implemented by the concrete app."""
        raise NotImplementedError

    def _calculator_logger_init(self) -> None:
        """Create this app's logger.
        Input: none.
        Output: sets `self.logger`; returns None.
        """
        self.logger = configure_app_logger(
            name="src.apps.calculator_app",
            log_file=self.log_file,
            instance=self,
        )

    def _load_history(self) -> None:
        """Load saved history and memory from the data file.
        Input: none.
        Output: sets `self.memory`; returns None.
        """
        self.memory = self.history.load(self.data_file, on_warning=self.logger.warning)
        self.logger.info(f"Loaded {len(self.history)} past calculations from {self.data_file}")


class OperandParser(AppFoundation):
    """Parse and validate numeric operands."""

    def _convert_one(self, arg: str) -> int | float:
        """Convert one argument string or resolve 'last'.
        Input: `arg` operand string.
        Output: parsed int or float; raises ValueError if invalid.
        """
        if arg.lower() == "last":
            last = self.history.last_result()
            if last is None:
                raise ValueError("No previous result yet")
            return last
        value = self._detect_numeric_type(arg)
        if value is None:
            raise ValueError(f"'{arg}' is not a valid number")
        return value

    def _convert_args(self, args: tuple) -> tuple | None:
        """Convert all operand strings to numbers.
        Input: `args` tuple of operand strings.
        Output: tuple of numbers, or None on error.
        """
        try:
            return tuple(self._convert_one(arg) for arg in args)
        except ValueError as e:
            self.logger.warning("%s", e)
            return None

    def _detect_numeric_type(self, text: str) -> int | float | None:
        """Parse text into a finite int or float.
        Input: `text` numeric string.
        Output: int, float, or None if not a finite number.
        """
        try:
            d = Decimal(text)
        except InvalidOperation:
            return None
        if not d.is_finite():
            return None
        if d == d.to_integral_value():
            return int(d)
        return float(d)


class AppRunner(OperandParser):
    """Independent command processing and interactive loop."""

    def _process_command(self, tokens: tuple) -> None:
        """Dispatch a validated command with its arguments.
        Input: `tokens` split command tuple.
        Output: runs handler or calculation and records result; returns None.
        """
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
        """Run the interactive calculator command loop.
        Input: none (reads stdin lines).
        Output: loops until `running` is False or EOF/Ctrl+C; returns None.
        """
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
