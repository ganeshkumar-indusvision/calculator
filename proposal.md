# Project Design Proposal — Modular Calculator + Unified Entrypoint

**Status:** proposal only. No source files have been changed.
**Branch:** `feat/last-iter` at `315e1a9`
**Execution:** step-by-step order and approval gates live in `migration-plan.md`.

## 1. Requirements from your direction

- No `calculator.py` or `task_runner.py` in the project root.
- No test files in the project root; tests live under `tests/`.
- Every Python module stays under **200 physical lines**.
- Split large responsibilities; group related code into focused modules.
- `python main.py` and `python src/main.py` start the normal calculator.
- `--worker` starts the task runner.
- `--worker N` starts exactly N workers.
- `--worker` without N uses `os.cpu_count() - 1` workers, minimum 1.

## 2. Proposed project design

```text
calculator/
├── main.py                              # ~10: thin wrapper -> src.cli
├── src/
│   ├── __init__.py                      # ~5
│   ├── main.py                          # ~12: sys.path bootstrap + wrapper
│   ├── cli.py                           # ~70: argparse + dispatch
│   └── calc/
│       ├── __init__.py                  # ~35: public exports
│       │
│       ├── domain/                      # pure calculator logic, no I/O
│       │   ├── __init__.py
│       │   ├── models.py                # ~45: Calculation, JobState, Job
│       │   ├── operations.py            # ~100: Calculator
│       │   ├── scientific.py            # ~120: ScientificCalculator
│       │   └── history.py               # ~115: History
│       │
│       ├── infra/                       # support services
│       │   ├── __init__.py
│       │   ├── config.py                # ~55: paths, worker default
│       │   ├── formatting.py            # ~80: JsonFormatter, ResultFormatter
│       │   ├── persistence.py           # optional later: shared JSON I/O
│       │   └── logging_setup.py         # optional later: logger factory
│       │
│       ├── apps/                        # user-facing application layers
│       │   ├── __init__.py
│       │   ├── commands.py              # ~70: command metadata tables
│       │   ├── parsing.py               # ~45: operand validation/conversion
│       │   ├── calculator_app.py        # ~169: CalculatorApp core
│       │   ├── calculator_handlers.py   # ~55: help/history/memory handlers
│       │   ├── runner_app.py            # ~110: TaskRunnerApp core
│       │   ├── runner_handlers.py       # ~95: submit/result/jobs handlers
│       │   └── runner_batch.py          # ~50: batch file handling
│       │
│       └── jobs/                        # background job machinery
│           ├── __init__.py
│           ├── errors.py                # ~15: JobNotFoundError, InvalidJobError
│           ├── views.py                 # ~40: job table formatting
│           ├── manager.py               # ~175: JobManager
│           └── worker.py                # ~60: Worker thread
│
├── tests/
│   ├── __init__.py
│   ├── data/
│   │   ├── __init__.py
│   │   ├── calculator_cases.py          # ~150: arithmetic fixtures
│   │   ├── scientific_cases.py          # ~120: fact/primes/fib fixtures
│   │   └── job_fixtures.py              # ~90: jobs/history fixture files
│   ├── test_cli.py                      # ~110
│   ├── test_operations.py               # ~120
│   ├── test_history.py                  # ~120
│   ├── test_scientific.py               # ~100
│   ├── test_formatting.py               # ~80
│   ├── test_calculator_app.py           # ~180
│   ├── test_job_manager.py              # ~180
│   ├── test_worker.py                   # ~150
│   ├── test_runner_app.py               # ~120
│   ├── test_structure.py                # ~40: enforces the 200-line rule
│   └── manual_concurrency.py            # ~100: not auto-discovered
│
├── docs/
├── output/                              # runtime artifacts, ignored
├── logs/                                # runtime logs, ignored
├── tmp/                                 # manual-test scratch, ignored
├── Makefile
├── Readme.md
└── proposal.md
```

All line counts are estimates; `tests/test_structure.py` enforces the real
limit.

### 2.1 Measured size audit of the current code

I measured the existing sections, not just estimated them. This is what drives
the split:

| Current unit | Physical lines | Fits 200? |
| --- | ---: | --- |
| `calculator.py` header/constants | 16 | yes |
| `JsonFormatter` | 12 | yes |
| `Calculator` | 77 | yes |
| `History` | 102 | yes |
| **`CalculatorApp`** | **271** | **no — must split** |
| `task_runner.py` header/constants | 20 | yes |
| `JobNotFoundError` + `InvalidJobError` | 12 | yes |
| `ScientificCalculator` | 94 | yes |
| `JobState` + `Job` | 23 | yes |
| `Utils` | 37 | yes |
| **`JobManager`** | **205** | **no — must split** |
| `Worker` | 40 | yes |
| **`TaskRunnerApp`** | **248** | **no — must split** |

So only three units exceed the limit, and each splits cleanly along a seam
that already exists:

| Oversized unit | Split into | Measured/estimated pieces |
| --- | --- | --- |
| `CalculatorApp` (271) | `calculator_app.py`, `parsing.py`, `calculator_handlers.py` | ~169 / ~45 / ~55 |
| `JobManager` (205) | `manager.py`, `store.py` | ~130 / ~75 |
| `TaskRunnerApp` (248) | `runner_app.py`, `runner_handlers.py`, `runner_batch.py` | ~110 / ~95 / ~50 |

`CalculatorApp` is the one that needs care: its `__init__` alone is 45 lines
because it inlines all 17 command definitions. Moving those tables into
`apps/commands.py` drops the core well below the limit without changing any
message.

None of the private helpers being extracted (`_validate_input`,
`_convert_args`, `_detect_numeric_type`, `_handle_batch`, and so on) are
referenced directly by the existing tests, so moving them is safe.

## 3. Module responsibilities

| Module | Responsibility |
| --- | --- |
| `calc/domain/models.py` | `Calculation` namedtuple, `JobState` enum, `Job` dataclass. No I/O. |
| `calc/domain/operations.py` | `Calculator`: operation table, input/output validation, `calculate()`. |
| `calc/domain/scientific.py` | `ScientificCalculator`: `fact`, `primes`, `fib`, big-number limits, overrides validation only. |
| `calc/domain/history.py` | `History`: entries, stats, `__len__`, `__str__`, save/load. |
| `calc/infra/config.py` | Repo paths (`DATA_FILE`, `LOG_FILE`, `JOBS_FILE`), `default_worker_count()`. |
| `calc/infra/formatting.py` | `JsonFormatter`, `ResultFormatter` (digit-count formatting). |
| `calc/infra/persistence.py` | Optional later: shared JSON I/O, atomic replace, `.bak` quarantine. |
| `calc/infra/logging_setup.py` | Optional later: logger creation/cleanup. |
| `calc/apps/commands.py` | Command names, arity, help text for calculator and runner. |
| `calc/apps/parsing.py` | Operand validation and text→number conversion (`_validate_input`, `_convert_args`, `_detect_numeric_type`). |
| `calc/apps/calculator_app.py` | `CalculatorApp`: input loop, dispatch, arithmetic calls, lifecycle. |
| `calc/apps/calculator_handlers.py` | Help, history, stats, clear, memory, exit, result recording. |
| `calc/apps/runner_app.py` | `TaskRunnerApp`: composition, command tables, startup/shutdown. |
| `calc/apps/runner_handlers.py` | `submit`, `result`, `jobs`, `workers` handlers. |
| `calc/apps/runner_batch.py` | Batch file reading and `batch` handler. |
| `calc/jobs/errors.py` | `JobNotFoundError`, `InvalidJobError`. |
| `calc/jobs/views.py` | Job table formatting (`show_jobs`). |
| `calc/jobs/manager.py` | `JobManager`: job dictionary, queue, lock, state transitions, save/load. |
| `calc/jobs/worker.py` | `Worker`: queue consumer and per-job execution. |

The package `calc/__init__.py` re-exports the public API so callers can use:

```python
from src.calc import Calculator, History, CalculatorApp
from src.calc import ScientificCalculator, TaskRunnerApp
```

## 4. Entrypoints and CLI

```text
python main.py                    -> CalculatorApp
python src/main.py                -> CalculatorApp
python -m src.main                -> CalculatorApp

python main.py --worker           -> TaskRunnerApp(max(1, cpu_count() - 1))
python main.py --worker 2         -> TaskRunnerApp(2)
python main.py --worker 3         -> TaskRunnerApp(3)
```

Both `main.py` files are thin bootstraps; the parser lives in `src/cli.py`.

### Root `main.py`

```python
from src.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
```

### `src/main.py`

Only a path bootstrap, so `python src/main.py` works from any directory:

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
```

### `src/cli.py`

- Contains `build_parser()`, `default_worker_count()`, and `main()`.
- No flag → `CalculatorApp().run()`.
- `--worker [N]` → `TaskRunnerApp(num_workers=...).run()`.
- `--worker` with no value uses `default_worker_count()`.
- `--worker 0` or negative values exit with argparse error code 2.
- Dispatching is the only place that decides calculator vs runner; the apps
  themselves stay ignorant of the CLI.

Sketch:

```python
def default_worker_count() -> int:
    return max(1, (os.cpu_count() or 1) - 1)


def positive_int(text: str) -> int:
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("worker count must be >= 1")
    return value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="calculator")
    parser.add_argument(
        "--worker",
        nargs="?",
        const=default_worker_count(),
        default=None,
        type=positive_int,
        metavar="N",
        help="run background jobs with N workers "
             "(default when N is omitted: CPU count - 1)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.worker is None:
        CalculatorApp().run()
    else:
        TaskRunnerApp(num_workers=args.worker).run()
    return 0
```

### `TaskRunnerApp` worker count

```python
class TaskRunnerApp(CalculatorApp):
    def __init__(self, num_workers: int | None = None) -> None:
        self.num_workers = num_workers if num_workers is not None else default_worker_count()
        if self.num_workers < 1:
            raise ValueError("num_workers must be >= 1")
        super().__init__()
        ...
```

`python main.py --worker` and direct `TaskRunnerApp()` both use CPU count - 1.
There is no separate legacy default of 3; the unified entrypoint is the
primary interface.

## 5. Test design

- All tests move under `tests/`.
- Test data is split into `tests/data/*` and reused by multiple test modules.
- Each test module stays under 200 lines.
- `tests/manual_concurrency.py` is not named `test_*`, so unittest discovery
  skips it; run it manually when needed.
- The current `tests/` runtime scratch directory conflicts with the test
  package; move scratch files to `tmp/`.
- `.gitignore` must stop ignoring `tests/*`; add `tmp/` and keep
  `output/*`, `logs/*`, `__pycache__/` ignored.
- `tests/test_structure.py` asserts:
  - every `.py` under `src/` and `tests/` is ≤ 200 lines;
  - `calculator.py` and `task_runner.py` do not exist in the repo root;
  - the package import surface exists.

Standard command:

```bash
python -m unittest discover -s tests -t . -v
```

## 6. Migration order

The executable order is **`migration-plan.md`**, not this section. It contains
the exact file-by-file steps, verification commands, rollback, and one approval
gate per step. Do not improvise an order from the tree above.

The ten waves are:

| Wave | Purpose |
| --- | --- |
| 0 | Guardrails: baseline, `.gitignore`, safe scratch dir, Makefile test target |
| 1 | Empty package skeleton and `config.py` |
| 2 | Calculator domain: models, operations, history, formatting |
| 3 | Remove module-global path dependencies from the apps |
| 4 | Split `CalculatorApp`: commands, parsing, handlers, core |
| 5 | Runner domain and jobs: scientific, job models, formatter, errors, manager, worker |
| 6 | Split `TaskRunnerApp`: handlers, batch, core, worker count |
| 7 | Move and split tests under `tests/` |
| 8 | CLI parser, dispatch, and the two `main.py` entrypoints |
| 9 | Re-exports, Makefile/README, remove root shims, structure test |

### Later spec/correctness fixes (after the migration)

These are behavior changes and get their own commits:

1. `runner.log` with time and thread name (current log lacks thread names).
2. CLI-boundary handling for arithmetic errors beyond
   `ValueError`/`ZeroDivisionError`.
3. Correct the unreachable "workers not started" message.
4. Correct the `_check_primes` wording while keeping `2` valid.
5. Remove stale ignored runtime files after confirming they are not needed.

## 7. Consequences of the redesign

- `from calculator import ...` and `from task_runner import ...` will no longer
  work. The public imports become `from src.calc import ...`.
- `python calculator.py` and `python task_runner.py` will be removed. The
  supported commands are `python main.py` and `python src/main.py`.
- **This directly conflicts with the written requirements**, so it needs a
  recorded decision before implementation:
  - `docs/requirements/project-1.md:250` lists `calculator.py` as the program
    and `test_calculator.py` as its tests.
  - `docs/requirements/project-2.md:37` says to start with
    `python task_runner.py`.
  - `docs/requirements/project-2.md:86` (TR-1) requires importing `Calculator`,
    `History`, and `CalculatorApp` **from `calculator.py`**.
  - `docs/requirements/project-2.md:89` (TR-4) requires that
    `python calculator.py` still works and that Project 1's tests pass
    *unchanged*.
  - `docs/requirements/project-2.md:291,319-320` names `task_runner.py` and
    `test_task_runner.py` as deliverables.
- Two ways to resolve it:
  - **A. Follow your stated preference:** delete the root modules, and add
    `docs/violations/modular-refactor.md` documenting the deviation. Requires
    the reviewer to accept it.
  - **B. Keep spec-compliant shims:** leave root `calculator.py` and
    `task_runner.py` as ~5-line re-export/entrypoint files while all real code
    lives under `src/`. TR-1/TR-4 still pass, but the root files you asked to
    remove still exist.
- The old test monkeypatching of `calculator.DATA_FILE` / `LOG_FILE` is
  replaced by explicit constructor arguments (`CalculatorApp(data_file=...,
  log_file=...)`), which is cleaner and works with the package layout.

## 7.1 Structural risks specific to the split

| Risk | Mitigation |
| --- | --- |
| `TaskRunnerApp` subclasses `CalculatorApp` and its `handle_command` / `_exit` call `super()` | Keep those two methods on the app core, not in a handler mixin. Handler modules are mixins only (`CalculatorApp(CalculatorCommandMixin)`), so the existing MRO and `super()` calls keep working. |
| `CalculatorApp.__init__` stores bound handler methods in `command_info` / `app_handlers` / `task_handlers` | Build the tables after the mixin methods exist; keep registration order, because `TaskRunnerApp.__init__` updates the tables after `super().__init__()`. |
| Runner handlers run before `self.manager` exists | Only register them in `TaskRunnerApp.__init__` after `JobManager` is constructed, matching the current order. |
| `Utils.memory` is re-synced after every command (`self.utils.memory = self.memory`) | Move the formatter without changing that hand-off; add a test for `ms` → formatted result → `mr`. |
| `sys.set_int_max_str_digits(0)` must run before any big-int formatting | Call it once from the package `__init__` import chain, before `ScientificCalculator` can format results. |
| `History` `.bak` quarantine behavior is asserted | Keep the same `.bak` filename and warning text when moving I/O into `persistence.py`. |

## 8. Verification

After each phase:

```bash
conda run -n ml python -m unittest discover -s tests -t . -v
ruff check src tests main.py
```

Entrypoint checks:

```bash
conda run -n ml python main.py --help
conda run -n ml python src/main.py --help
conda run -n ml python -m src.main --help

printf 'add 4 5\nhistory\nstats\nquit\n' | conda run -n ml python main.py

printf 'submit add 4 5\nresult 1\nquit\n' | conda run -n ml python main.py --worker 2
```

Structure check:

```bash
conda run -n ml python -m unittest tests.test_structure -v
```

Done means:

- every module is ≤ 200 lines;
- no `calculator.py`, `task_runner.py`, or test files in the repo root;
- all original test assertions are preserved in the new test layout;
- both entrypoints work with and without `--worker`;
- `--worker` uses CPU count - 1 by default and honors explicit counts;
- the existing calculation messages, JSON schemas, job states, and shutdown
  behavior are unchanged.

## 9. Decisions to confirm

1. Package name `src/calc/` (recommended) vs `src/calculator/`.
2. Delete the root `calculator.py` / `task_runner.py` entirely (your stated
   preference, requires a documented deviation from TR-1/TR-4), or keep them
   as ~5-line re-export shims so the written requirements still pass.
3. Apply `cpu_count() - 1` to direct `TaskRunnerApp()` as well as
   `--worker` (recommended), or keep the current 3-worker default there.
4. Enforce the 200-line rule in `tests/test_structure.py` for both `src/` and
   `tests/` (recommended).
5. Accept the Phase 0 `tests/` fixes: `.gitignore` no longer ignoring
   `tests/*`, and `test_concurency.py` writing to `tmp/concurrency` instead of
   deleting `tests/`.
