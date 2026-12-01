"""Runner runtime state and helper methods."""

from src.apps.scaledCalculatorApp import (
    NUM_WORKERS,
    JobManager,
    Path,
    RunnerAppHandler,
    Utils,
    Worker,
)


class RunnerAppHelper(RunnerAppHandler):
    """Own runner runtime state, lifecycle, dispatch, and file-reading helpers."""

    def __init__(self, jobs_file=None, num_workers: int | None = None, **kwargs) -> None:
        """Set up runner state after the calculator chain is initialized.
        Input: optional `jobs_file`, `num_workers`; `kwargs` passed up the chain.
        Output: creates utils, manager, and workers; starts workers and loads jobs.
        """
        super().__init__(**kwargs)
        num_workers = NUM_WORKERS if num_workers is None else num_workers
        if num_workers < 1:
            raise ValueError(f"num_workers must be >= 1, got {num_workers}")
        self.utils = Utils(self.calculator)
        self.utils.memory = self.memory

        self._workers_started = False
        self.manager = JobManager(
            self.calculator,
            self.history,
            self.utils,
            logger=self.logger,
            data_file=self.data_file,
            jobs_file=jobs_file,
        )
        self.workers = [Worker(f"worker-{i}", self.manager) for i in range(1, num_workers + 1)]
        self.start_worker()
        self._load_manager()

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

    def _show_workers(self) -> None:
        """Log status of every worker thread.
        Input: none.
        Output: logs each worker's status; returns None.
        """
        if not self._workers_started:
            self.logger.info("(workers not started — submit a job first)")
            return
        for worker in self.workers:
            self.logger.info(worker.status())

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
