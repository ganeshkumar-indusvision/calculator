"""Task runner application."""

from src.apps.runnerhelper import (
    NUM_WORKERS,
    Calculator,
    CalculatorApp,
    JobManager,
    RunnerAppBase,
    RunnerAppHandler,
    ScientificCalculator,
    Utils,
    Worker,
)


class ScaledCalculatorApp(CalculatorApp, RunnerAppBase):
    """The calculator app plus background job commands."""

    def __init__(self, data_file=None, log_file=None, jobs_file=None, num_workers: int | None = None) -> None:
        """Initialize task runner state, job manager, and workers.
        Input: optional `data_file`, `log_file`, `jobs_file`, `num_workers`.
        Output: sets manager/workers and loads jobs; returns None.
        """
        super().__init__(data_file=data_file, log_file=log_file)
        num_workers = num_workers if num_workers is not None else NUM_WORKERS
        if num_workers < 1:
            raise ValueError(f"num_workers must be >= 1, got {num_workers}")
        self.utils = Utils(self.calculator)
        self.utils.memory = self.memory
        RunnerAppHandler.__init__(self)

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

    def _make_calculator(self) -> Calculator:
        """Create the scientific calculator instance.
        Input: none.
        Output: a ScientificCalculator instance.
        """
        return ScientificCalculator()

    def _display_result(self,op, operands, result):
        """Format and log one scientific or basic result.
        Input: `op`, `operands`, `result`.
        Output: logs formatted message; returns None.
        """
        msg = self.utils.formate_msg(op,result)
        self.logger.debug(f"{op} {operands} {msg}")
        self.logger.info("%s", msg)

    def _record_result(self, op, operands, result) -> None:
        """Record a typed calculation under the job manager's lock.
        Input: `op`, `operands`, `result`.
        Output: appends to history and saves through the base; returns None.
        """
        with self.manager.lock:
            super()._record_result(op, operands, result)

    def _exit(self) -> None:
        """Stop workers, save jobs, and exit cleanly.
        Input: none.
        Output: joins workers, saves jobs, calls super()._exit(); returns None.
        """
        self.manager.stop_event.set()
        if self._workers_started:
            running = sum(1 for w in self.workers if w.current_job is not None)
            if running:
                word = "job" if running == 1 else "jobs"
                self.logger.info(f"Waiting for {running} {word} to finish...")
            for worker in self.workers:
                worker.thread.join()

        total = len(self.manager.jobs)
        self.logger.info("Saving jobs, please wait...")
        self.manager.save()

        word = "job" if total == 1 else "jobs"
        self.logger.info(f"Saved {total} {word} to {self.manager.jobs_file.name}.")
        super()._exit()

    def handle_command(self, command: str) -> None:
        """Route task commands locally and delegate others.
        Input: `command` raw user input string.
        Output: dispatches command and syncs memory; returns None.
        """
        tokens = tuple(command.split())

        if tokens and tokens[0].lower() in self.task_handlers:
            self._process_task_command(tokens)
            return

        super().handle_command(command)
        self.utils.memory = self.memory

    def __del__(self) -> None:
        """Clear manager logger handlers on deletion.
        Input: none.
        Output: clears handlers and calls super().__del__(); returns None.
        """
        if hasattr(self, "manager"):
            self.manager.logger.handlers.clear()
        super().__del__()
