"""Job manager helpers: submission, persistence, state transitions, and views."""

from src.jobs import (
    Calculation,
    Job,
    JobState,
    Path,
    configure_worker_logger,
    json,
    logging,
    os,
    raise_job_error,
    time,
)


class JobHelper:
    """Provide job operations used by JobManager."""

    def batch_submit(self, jobs: list[tuple[str, tuple]]) -> list[int]:
        """Add multiple jobs to the queue and save once. Input: `jobs` pairs. Output: their ids."""
        if not jobs:
            return []
        with self.lock:
            job_ids = [self._enqueue(command, operands).id for command, operands in jobs]
        self.save()
        return job_ids

    def _init_file_logger(self, logger: logging.Logger) -> logging.Logger:
        """Configure the worker file logger. Input: `logger`. Output: the worker logger."""
        return configure_worker_logger(logger)

    def submit(self, command: str, operands: tuple) -> int:
        """Queue one job and save it. Input: `command`, `operands`. Output: the job id."""
        # Here, lock needed because there is Read and write operation
        with self.lock:
            job = self._enqueue(command, operands)
        self.save()
        self.logger.info(f"Job-{job.id} Queued ({command} {operands})")
        return job.id

    def _enqueue(self, command: str, operands: tuple) -> Job:
        """Create and queue a job with the next id. Input: `command`, `operands`. Output: the stored Job."""
        job_id = self._next_id
        self._next_id += 1
        job = Job(id=job_id, command=command, operands=tuple(operands))
        self.jobs[job_id] = job
        self.queue.put(job_id)
        return job

    def get(self, job_id: int) -> Job:
        """Return a job by id. Input: `job_id`. Output: the Job, or raises JobNotFoundError."""
        with self.lock:
            if job_id not in self.jobs:
                raise_job_error("not_found", job_id=job_id)
            return self.jobs[job_id]

    def record_calculation(self, op: str, operands: tuple, result: object, data_file: Path | None = None, memory: object = None) -> None:
        """Record a finished calculation and persist history. Input: `op`, `operands`, `result`, optional `data_file`/`memory`. Output: None."""
        with self.lock:
            value = result[0] if op == "primes" else result
            value, _ = self.utils.check_digit(value)
            self.history.add(Calculation(op, tuple(operands), value))
            target_file = data_file or self.data_file
            if target_file:
                mem = self.utils.memory if memory is None else memory
                try:
                    self.history.save(target_file, mem)
                except OSError as e:
                    self.logger.warning(f"Could not save history: {e}")

    def finish(self, job_id: int, result: object) -> None:
        """Mark a job done and record its result. Input: `job_id`, `result`. Output: None."""
        with self.lock:
            if job_id not in self.jobs:
                return
            job = self.jobs[job_id]
            job.finished_at = time.time()
            job.result = result
            self.record_calculation(job.command, job.operands, result)
            job.state = JobState.DONE
        self.save()
        formatted = self.utils.formate_msg(job.command, result)
        self.logger.info(f"Job {job_id} Finished ({job.command} {job.operands} = {formatted})")

    def fail(self, job_id: int, error: str) -> None:
        """Mark a job failed with an error message. Input: `job_id`, `error`. Output: None."""
        with self.lock:
            if job_id not in self.jobs:
                return
            job = self.jobs[job_id]
            job.finished_at = time.time()
            job.error = error
            job.state = JobState.FAILED
        self.save()
        self.logger.error(f"Job {job_id} Failed ({job.command} {job.operands} Error = {error})")

    def save(self) -> None:
        """Persist all jobs to the jobs file. Input: none. Output: None."""
        # Currenty this i feel need iteration we can improve this problem.
        with self.lock:
            data = {
                str(job_id): {
                    "id": job.id, "command": job.command, "operands": tuple(job.operands),
                    "state": job.state.value, "result": job.result, "error": job.error,
                    "started_at": job.started_at, "finished_at": job.finished_at,
                }
                for job_id, job in self.jobs.items()
            }
            try:
                self.atomic_writer.write_json(self.jobs_file, data)
            except OSError as e:
                self.logger.warning(f"Could not save jobs: {e}")

    def mark_running(self, job_id: int) -> Job | None:
        """Mark a queued job as running. Input: `job_id`. Output: the Job, or None if stopping/unknown."""
        with self.lock:
            if self.stop_event.is_set() or job_id not in self.jobs:
                return None
            job = self.jobs[job_id]
            job.state = JobState.RUNNING
            job.started_at = time.time()
        self.save()
        self.logger.debug(f"Job {job_id} Running ({job.command} {job.operands})")
        return job

    def load(self) -> int:
        """Load jobs from disk and mark unfinished ones interrupted. Input: none. Output: count loaded."""
        if not self.jobs_file.exists():
            return 0
        try:
            with open(self.jobs_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, dict):
                raise TypeError("Top-level JSON must be an object")
            loaded: dict[int, Job] = {}
            for item in data.values():
                state = JobState(item["state"])
                error = item.get("error")
                if state in (JobState.QUEUED, JobState.RUNNING):
                    state, error = JobState.FAILED, "interrupted"
                job = Job(
                    id=item["id"], command=item["command"], operands=tuple(item["operands"]),
                    state=state, result=item["result"], error=error,
                    started_at=item["started_at"], finished_at=item["finished_at"],
                )
                loaded[job.id] = job
        except (json.JSONDecodeError, OSError, KeyError, TypeError, ValueError, AttributeError):
            back_file = self.jobs_file.with_name(self.jobs_file.name + ".bak")
            try:
                os.replace(self.jobs_file, back_file)
                self.info_logger.warning(f"Warning: {self.jobs_file} was invalid. Renamed to {back_file.name}.")
            except OSError:
                self.info_logger.warning(f"Warning: could not read {self.jobs_file}. Starting empty.")
            return 0
        with self.lock:
            self.jobs.update(loaded)
            if self.jobs:
                self._next_id = max(self.jobs.keys()) + 1
            return len(loaded)

    def show_jobs(self) -> str:
        """Render all jobs as a text table. Input: none. Output: formatted job listing or "No jobs yet"."""
        with self.lock:
            snapshot = {
                jid: (j.command, j.operands, j.state, j.duration, j.error)
                for jid, j in self.jobs.items()
            }
        if not snapshot:
            return "No jobs yet"
        lines = []
        for job_id in sorted(snapshot):
            cmd, ops, state, dur, err = snapshot[job_id]
            cmd_str = f"{cmd} {' '.join(str(o) for o in ops)}".strip()
            if state == JobState.DONE:
                dur_s = f"{dur:.2f}s" if dur is not None else "0.00s"
                lines.append(f" {job_id:<2} {cmd_str:<16} DONE    {dur_s}")
            elif state == JobState.FAILED:
                lines.append(f" {job_id:<2} {cmd_str:<16} FAILED  {err or ''}")
            elif state == JobState.RUNNING:
                lines.append(f" {job_id:<2} {cmd_str:<16} RUNNING")
            else:
                lines.append(f" {job_id:<2} {cmd_str:<16} QUEUED")
        return "\n".join(lines)
