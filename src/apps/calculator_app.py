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
