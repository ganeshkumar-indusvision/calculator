"""Runner command registration and status handlers."""


class RunnerAppHandler:
    """Register runner commands and inspect worker status."""

    def __init__(self) -> None:
        """Register runner commands and handler mappings.
        Input: none.
        Output: updates `command_info`, `app_handlers`, sets `task_handlers`; returns None.
        """
        self.command_info.update({
            "fact": (1, "Calculate factorial of n", "\nExample: \n> fact 5 \n> 120"),
            "primes": (1, "Count primes <= n and largest prime", "\nExample: \n> primes 10 \n> 4 primes, largest 7"),
            "fib": (1, "Calculate nth Fibonacci number", "\nExample: \n> fib 10 \n> 55"),
            "submit": (2, "Submit a calculation as background job", "\nExample: \n> submit primes 2000000 \n> Job 1 queued"),
            "batch": (1, "Submit calculations from a file", "\nExample: \n> batch sums.txt \n> Queued 4 jobs"),
            "jobs": (0, "List all background jobs", "\nExample: \n> jobs \n> Displays all jobs"),
            "result": (1, "Show the result of a background job", "\nExample: \n> result 1 \n> Shows job result"),
            "workers": (0, "Show status of worker threads", "\nExample: \n> workers \n> Displays worker status"),
        })
        self.app_handlers.update({
            "jobs": self._show_jobs,
            "workers": self._show_workers,
        })
        self.task_handlers = {
            "submit": self._handle_submit,
            "batch": self._handle_batch,
            "result": self._handle_result,
        }

    def validate_request(self, op: str, *args: object) -> None:
        """Check operation existence and argument count.
        Input: `op` command name, `args` operands.
        Output: None; raises ValueError if invalid.
        """
        if op not in self.calculator.operations:
            raise ValueError(f"Unknown operation: {op}")

        expected, _ = self.calculator.operations[op]

        if len(args) != expected:
            raise ValueError(f"{op} requires {expected} argument(s)")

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
