"""Job errors."""


class JobNotFoundError(LookupError):
    """Raised when a job id is not present in the manager."""

    def __init__(self, job_id: int) -> None:
        """Store the missing id and build the message.
        Input: `job_id` integer.
        Output: initializes the LookupError; returns None.
        """
        self.job_id = job_id
        super().__init__(f"No job with id {job_id}")

class InvalidJobError(ValueError):
    """Raised when a job submission has an invalid operation or operands."""

    def __init__(self, op: str, reason: str) -> None:
        """Store the operation and reason, then build the message.
        Input: `op` command name, `reason` description.
        Output: initializes the ValueError; returns None.
        """
        self.op = op
        self.reason = reason
        super().__init__(reason)
