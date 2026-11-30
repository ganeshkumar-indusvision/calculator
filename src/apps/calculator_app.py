"""Interactive calculator application."""

from src.apps.calculatorapp import (
    Calculation,
    Calculator,
    CalculatorAppHandler,
)


class CalculatorApp(CalculatorAppHandler):
    """Reads commands from the user and prints results."""

    def __init__(self, data_file=None, log_file=None) -> None:
        """Initialize calculator state, history, and logger.
        Input: `data_file`, `log_file` optional paths.
        Output: sets app attributes and loads history; returns None.
        """
        super().__init__(data_file=data_file, log_file=log_file)

    def _make_calculator(self) -> Calculator:
        """Return the calculator instance; override to use a subclass.
        Input: none.
        Output: a Calculator instance.
        """
        return Calculator()

    def _display_result(self,op, operands, result):
        """Print one calculation result.
        Input: `op`, `operands`, `result`.
        Output: logs the result; returns None.
        """
        self.logger.debug(f"{op} {operands} {result}")
        self.logger.info("%s", result)

    def _record_result(self, op, operands, result) -> None:
        """Add a typed calculation to history and save it.
        Input: `op`, `operands`, `result`.
        Output: appends to history, saves file; returns None.
        """
        self.history.add(Calculation(op, operands, result))
        try:
            self.history.save(self.data_file, self.memory)
        except OSError as e:
            self.logger.warning(f"Warning: could not save history: {e}")

    def handle_command(self, command: str) -> None:
        """Parse and execute a single command.
        Input: `command` raw user input string.
        Output: validates and dispatches command; returns None.
        """
        if not command:
            self.app_handlers["help"]()
            return

        tokens = tuple(command.split())
        if not self._validate_input(tokens):
            return

        self._process_command(tokens)

    def _exit(self) -> None:
        """Save state and stop the loop.
        Input: none.
        Output: saves history, sets `running` False; returns None.
        """
        try:
            self.history.save(self.data_file, self.memory)
            self.logger.info(f"\nSaved {len(self.history)} calculations to {self.data_file}. Goodbye!")
        except OSError as e:
            self.logger.warning(f"\nCould not save to {self.data_file}: {e}. Goodbye!")
        self.running = False

    def __del__(self):
        """Clean up logger handlers on deletion.
        Input: none.
        Output: closes and removes handlers; returns None.
        """
        if hasattr(self, "logger"):
            for handler in self.logger.handlers[:]:
                self.logger.removeHandler(handler)
                handler.close()
