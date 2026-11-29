"""History and runtime state base."""

from src.calculator.core.history import History
from src.calculator.core.models import Calculation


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
