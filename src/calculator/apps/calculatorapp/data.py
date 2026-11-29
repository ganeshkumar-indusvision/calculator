"""App data paths, logger setup, and saved-state loading."""

from src.calculator.config import DATA_FILE, LOG_FILE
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


    def __del__(self):
        """Clean up logger handlers to prevent file descriptor leaks."""
        if hasattr(self, "logger"):
            for handler in self.logger.handlers[:]:
                self.logger.removeHandler(handler)
                handler.close()
