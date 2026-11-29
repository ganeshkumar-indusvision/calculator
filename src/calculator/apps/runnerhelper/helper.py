"""Task runner lifecycle and dispatch helpers."""


class RunnerAppHelper:
    """Non-overridden runner startup and task command dispatch."""

    def _load_manager(self) -> None:
        jobs = self.manager.load()
        self.logger.info(f"Loaded {jobs} past jobs from {self.manager.jobs_file}")

    def start_worker(self) -> None:
        for w in self.workers:
            w.thread.start()
        self._workers_started = True

    def _process_task_command(self, tokens: tuple) -> None:
        op = tokens[0].lower()
        args = tokens[1:]

        handler = self.task_handlers.get(op)
        if handler:
            handler(args)
