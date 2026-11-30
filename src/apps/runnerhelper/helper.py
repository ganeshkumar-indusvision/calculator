"""Small helper methods for runner startup, dispatch, and batch file reads."""

from src.apps.runnerhelper import Path, RunnerAppHandler


class RunnerAppHelper(RunnerAppHandler):
    """Small lifecycle, dispatch, and file-reading helpers for ScaledCalculatorApp."""

    def _load_manager(self) -> None:
        """Load saved jobs from disk into manager.
        Input: none.
        Output: logs loaded job count; returns None.
        """
        jobs = self.manager.load()
        self.logger.info(f"Loaded {jobs} past jobs from {self.manager.jobs_file}")

    def start_worker(self) -> None:
        """Start all worker background threads.
        Input: none.
        Output: starts threads and sets `_workers_started`; returns None.
        """
        for w in self.workers:
            w.thread.start()
        self._workers_started = True

    def _process_task_command(self, tokens: tuple) -> None:
        """Dispatch a runner-specific command token tuple.
        Input: `tokens` split command tuple.
        Output: calls matching task handler; returns None.
        """
        op = tokens[0].lower()
        args = tokens[1:]

        handler = self.task_handlers.get(op)
        if handler:
            handler(args)

    def _read_batch_file(self, path: Path) -> list[str] | None:
        """Read non-missing batch file into lines.
        Input: `path` file path.
        Output: list of lines, or None on read error.
        """
        try:
            return path.read_text(encoding="utf-8").splitlines()
        except FileNotFoundError:
            self.logger.warning(f"File not found: {path.name}")
        except OSError as e:
            self.logger.warning(f"Could not read {path.name}: {e}")
        return None
