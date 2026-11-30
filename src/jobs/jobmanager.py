"""Job manager initialization."""

from typing import TYPE_CHECKING

from src.jobs.jobhelper import (
    JOBS_FILE,
    History,
    Job,
    JobHelper,
    JobViews,
    JsonFileWriter,
    Path,
    ScientificCalculator,
    logging,
    queue,
    threading,
)

if TYPE_CHECKING:
    from src.apps.utils import Utils


class JobManager(JobHelper, JobViews):
    """Manage queued calculation jobs and their persisted state."""

    def __init__(self, calculator: ScientificCalculator, history: History, utils: "Utils", logger: logging.Logger, jobs_file: Path | None = None, data_file: Path | None = None) -> None:
        """Set up job state, manager logger, and atomic writer.
        Input: `calculator`, `history`, `utils`, `logger`, optional `jobs_file` / `data_file`.
        Output: initializes manager attributes; returns None.
        """
        self.calculator = calculator
        self.history = history
        self.jobs: dict[int, Job] = {}
        self.queue: queue.Queue[int] = queue.Queue()
        self.lock = threading.RLock()
        self.stop_event = threading.Event()
        self._next_id: int = 1
        self.jobs_file = jobs_file if jobs_file is not None else JOBS_FILE
        self.utils = utils
        self.logger = self._init_file_logger(logger)
        self.info_logger = logger
        self.data_file = data_file
        self.atomic_writer = JsonFileWriter()
