"""Calculator app command handler table."""


class CalculatorAppHandler:
    """Build the command table mapping names to bound handler methods.
    Input: none; `self` must be the app instance.
    Output: sets `self.app_handlers`; returns None.
    """
    def build_app_handlers(self):
        """Return the command table with methods bound to this app instance."""
        return {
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

    def _help(self, op: str | None = None) -> None:
        """Show every command, or details for one command.
        Input: `op` optional command name.
        Output: logs help text; returns None.
        """
        if op is None:
            for key, value in self.command_info.items():
                self.logger.info("%s : %s", key, value[1])
        elif op in self.command_info:
            self._command_help(op)
        else:
            self.logger.warning(f"Unknown command '{op}'. Type 'help' to see options.")

    def _command_help(self, op: str) -> None:
        """Show description and example for one command.
        Input: `op` command name.
        Output: logs description and example; returns None.
        """
        self.logger.info("%s : %s %s", op, self.command_info[op][1], self.command_info[op][2])

    def _print_history(self) -> None:
        """Print every past calculation.
        Input: none.
        Output: logs the history; returns None.
        """
        self.logger.info("%s", self.history)

    def _print_stats(self) -> None:
        """
        Print count, min, max, and average of results.
        Input: none.
        Output: logs the stats; returns None.
        """
        stats = self.history.stats()
        if stats["count"] == 0:
            self.logger.info("No calculations yet")
            return
        self.logger.info(f"count: {stats['count']}, min: {stats['min']}, "
                         f"max: {stats['max']}, average: {stats['average']:.2f}")

    def _clear_history(self) -> None:
        """Clear the history and persist it.
        Input: none.
        Output: empties history, saves file, logs result; returns None.
        """
        self.history.clear()
        try:
            self.history.save(self.data_file, self.memory)
        except OSError as e:
            self.logger.warning(f"Warning: could not save history: {e}")
        self.logger.info("History cleared")

    def _memory_store(self) -> None:
        """Store the last result in memory.
        Input: none.
        Output: sets `self.memory`, saves file, logs result; returns None.
        """
        last = self.history.last_result()
        if last is None:
            self.logger.info("No previous result yet")
            return
        self.memory = last
        try:
            self.history.save(self.data_file, self.memory)
        except OSError as e:
            self.logger.warning(f"Warning: could not save memory: {e}")
        self.logger.info(f"Stored {last} in memory")

    def _memory_recall(self) -> None:
        """Print the stored memory value.
        Input: none.
        Output: logs memory or a notice; returns None.
        """
        if self.memory is None:
            self.logger.info("Memory is empty")
            return
        self.logger.info("%s", self.memory)

    def _memory_clear(self) -> None:
        """Clear memory and persist it.
        Input: none.
        Output: sets `self.memory` to None, saves file, logs result; returns None.
        """
        self.memory = None
        try:
            self.history.save(self.data_file, self.memory)
        except OSError as e:
            self.logger.warning(f"Warning: could not save memory: {e}")
        self.logger.info("Memory cleared")
