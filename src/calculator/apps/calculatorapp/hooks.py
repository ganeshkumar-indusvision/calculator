"""Overridable hooks for CalculatorApp subclasses."""

from src.calculator.core.calculator import Calculator


class CalculatorHooks:
    """Hook methods meant to be overridden by subclasses such as TaskRunnerApp."""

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

    def handle_command(self, command: str) -> None:
        """Parse and execute a single command."""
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
        """Clean up logger handlers to prevent file descriptor leaks."""
        if hasattr(self, "logger"):
            for handler in self.logger.handlers[:]:
                self.logger.removeHandler(handler)
                handler.close()
