"""Base state, operand parsing, and built-in command handlers for CalculatorApp."""

from src.apps import (
    DATA_FILE,
    LOG_FILE,
    Calculator,
    Decimal,
    History,
    InvalidOperation,
    configure_app_logger,
)


class CalculatorBase:
    """Own shared state, operand parsing, and built-in non-math commands."""

    def __init__(self, data_file=None, log_file=None) -> None:
        """Initialize calculator state, history, logger, and command tables. Input: `data_file`, `log_file`. Output: None."""
        self.calculator = self._make_calculator()
        self.data_file = data_file if data_file is not None else DATA_FILE
        self.log_file = log_file if log_file is not None else LOG_FILE
        self.history = History()
        self.memory: int | float | None = None
        self.running = True
        self._calculator_logger_init()
        self._load_history()
        self.command_info: dict[str, tuple[int, str, str]] = {
            "add": (2, "Add two numbers", "\nExample: \n> add 1 3 \n> 4"),
            "sub": (2, "Subtract two numbers ", "\nExample: \n> sub 5 2 \n> 3"),
            "mul": (2, "Multiply two numbers ", "\nExample: \n> mul 5 2 \n> 10"),
            "div": (2, "Divide two numbers ", "\nExample: \n> div 10 2 \n> 5"),
            "pow": (2, "Raise a number to a power ", "\nExample: \n> pow 2 3 \n> 8"),
            "mod": (2, "Find the remainder of a division ", "\nExample: \n> mod 10 3 \n> 1"),
            "sqrt": (1, "Calculate the square root of a number ", "\nExample: \n> sqrt 25 \n> 5"),
            "abs": (1, "Calculate the absolute value of a number ", "\nExample: \n> abs -10 \n> 10"),
            "help": (0, "Show this help message ", "\nExample: \n> help \n> Displays all available commands"),
            "exit": (0, "Exit the calculator ", "\nExample: \n> exit \n> Exits the calculator"),
            "ms": (0, "Store the last result in memory ", "\nExample: \n> ms \n> Result stored in memory"),
            "mr": (0, "Recall the value from memory ", "\nExample: \n> mr \n> 10"),
            "mc": (0, "Clear the memory ", "\nExample: \n> mc \n> Memory cleared"),
            "history": (0, "Show the history of calculations ", "\nExample: \n> history \n> Displays calculation history"),
            "stats": (0, "Show statistics about the history ", "\nExample: \n> stats \n> Displays calculation statistics"),
            "clear": (0, "Clear the history of calculations ", "\nExample: \n> clear \n> History cleared"),
            "quit": (0, "Exit the calculator ", "\nExample: \n> quit \n> Exits the calculator"),
        }
        self.app_handlers = {
            "help": self._help,
            "history": self._print_history,
            "stats": self._print_stats,
            "clear": self._clear_history,
            "ms": self._memory_store,
            "mr": self._memory_recall,
            "mc": self._memory_clear,
            "exit": self._exit,
            "quit": self._exit,
        }

    def _make_calculator(self) -> Calculator:
        """Return the calculator instance; override to use a subclass. Input: none. Output: Calculator."""
        return Calculator()

    def _calculator_logger_init(self) -> None:
        """Create this app's logger. Input: none. Output: sets `self.logger`; returns None."""
        self.logger = configure_app_logger(
            name="src.apps.calculator_app",
            log_file=self.log_file,
            instance=self,
        )

    def _load_history(self) -> None:
        """Load saved history and memory from the data file. Input: none. Output: sets `self.memory`; returns None."""
        self.memory = self.history.load(self.data_file, on_warning=self.logger.warning)
        self.logger.info(f"Loaded {len(self.history)} past calculations from {self.data_file}")

    def _save_history(self, label: str = "history") -> None:
        """Persist history and memory, logging a warning on write error. Input: `label`. Output: None."""
        try:
            self.history.save(self.data_file, self.memory)
        except OSError as e:
            self.logger.warning(f"Warning: could not save {label}: {e}")

    def _convert_one(self, arg: str) -> int | float:
        """Convert one argument string or resolve 'last'. Input: `arg`. Output: int or float; raises ValueError."""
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
        """Convert all operand strings to numbers. Input: `args` tuple. Output: tuple of numbers or None."""
        try:
            return tuple(self._convert_one(arg) for arg in args)
        except ValueError as e:
            self.logger.warning("%s", e)
            return None

    def _detect_numeric_type(self, text: str) -> int | float | None:
        """Parse text into a finite int or float. Input: `text` string. Output: int, float, or None."""
        try:
            d = Decimal(text)
        except InvalidOperation:
            return None
        if not d.is_finite():
            return None
        if d == d.to_integral_value():
            return int(d)
        return float(d)

    def _validate_input(self, command: tuple) -> bool:
        """Check whether the command name is registered. Input: `command` tuple. Output: bool."""
        if command[0].lower() not in self.command_info:
            self.logger.warning(f"Unknown command '{command[0]}'. Type 'help' to see options.")
            return False
        return True

    def _help(self, op: str | None = None) -> None:
        """Show every command, or details for one command. Input: `op` optional name. Output: logs help; returns None."""
        if op is None:
            for key, value in self.command_info.items():
                self.logger.info("%s : %s", key, value[1])
        elif op in self.command_info:
            self._command_help(op)
        else:
            self.logger.warning(f"Unknown command '{op}'. Type 'help' to see options.")

    def _command_help(self, op: str) -> None:
        """Show description and example for one command. Input: `op` command name. Output: logs details; returns None."""
        self.logger.info("%s : %s %s", op, self.command_info[op][1], self.command_info[op][2])

    def _print_history(self) -> None:
        """Print every past calculation. Input: none. Output: logs history; returns None."""
        self.logger.info("%s", self.history)

    def _print_stats(self) -> None:
        """Print count, min, max, and average of results. Input: none. Output: logs stats; returns None."""
        stats = self.history.stats()
        if stats["count"] == 0:
            self.logger.info("No calculations yet")
            return
        self.logger.info(
            f"count: {stats['count']}, min: {stats['min']}, "
            f"max: {stats['max']}, average: {stats['average']:.2f}"
        )

    def _clear_history(self) -> None:
        """Clear the history and persist it. Input: none. Output: empties history, saves file; returns None."""
        self.history.clear()
        self._save_history("history")
        self.logger.info("History cleared")

    def _memory_store(self) -> None:
        """Store the last result in memory. Input: none. Output: sets `self.memory`, saves file; returns None."""
        last = self.history.last_result()
        if last is None:
            self.logger.info("No previous result yet")
            return
        self.memory = last
        self._save_history("memory")
        self.logger.info(f"Stored {last} in memory")

    def _memory_recall(self) -> None:
        """Print the stored memory value. Input: none. Output: logs memory or notice; returns None."""
        if self.memory is None:
            self.logger.info("Memory is empty")
            return
        self.logger.info("%s", self.memory)

    def _memory_clear(self) -> None:
        """Clear memory and persist it. Input: none. Output: sets `self.memory` to None, saves file; returns None."""
        self.memory = None
        self._save_history("memory")
        self.logger.info("Memory cleared")
