"""Calculator app non-overridden lifecycle, persistence, and command-loop helpers."""

from src.calculator.core.models import Calculation
from src.calculator.utils.logging_setup import configure_app_logger


class Data:
    """Resolve data/log paths, create the logger, and load saved history.
    Input: `data_file`, `log_file` optional paths.
    Output: sets `data_file`, `log_file`, `logger`, `memory`; returns None.
    """
    def _calculator_logger_init(self) -> None:
        """Create this app's logger.
        Input: none.
        Output: sets `self.logger`; returns None.
        """
        self.logger = configure_app_logger(
            name="src.calculator.apps.calculator_app",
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


class HistoryHelper:
    """Own the history, memory, and running flag.
    Input: none.
    Output: sets `history`, `memory`, `running`; returns None.
    """
    def _record_result(self, op, operands, result) -> None:
        """Add a calculation to history and save it.
        Input: `op`, `operands`, `result`.
        Output: appends to history, saves file; returns None.
        """
        self.history.add(Calculation(op, operands, result))
        try:
            self.history.save(self.data_file, self.memory)
        except OSError as e:
            self.logger.warning(f"Warning: could not save history: {e}")


class AppRunner:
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
