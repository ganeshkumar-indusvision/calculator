# Migration Plan — One Tiny Step at a Time

**Status:** plan only. No source file has been changed.
**Companion:** `proposal.md` (design) and this file (execution order).
**Baseline:** branch `feat/last-iter`, commit `315e1a9`, 63 tests passing.

This plan assumes the person or model executing it does **not** need to
understand the whole codebase. Every step is a mechanical move with an exact
verification and a hard stop.

---

## 1. How this plan is executed

1. The agent performs **exactly one step** from section 5.
2. The agent runs that step's verification commands.
3. The agent reports the result using the template in section 4.
4. The agent **stops** and waits.
5. The user replies `ok S07` (or `next`).
6. Only then does the agent start the next step.

No step may be skipped, reordered, merged, or "improved" without the user
saying so. If the user changes topic, the agent does not touch code.

---

## 2. Non-negotiable rules

1. **One move per step.** Never move two classes in one step.
2. **No behavior changes during the migration.** Do not change messages,
   rounding, JSON keys, defaults, exception types, lock usage, thread counts,
   or the order of operations.
3. **Copy → delete → re-export.** Never leave two real definitions of the same
   name. The old module imports the name from the new module.
4. **`__init__.py` files stay empty** until S50. Early re-exports create
   circular imports.
5. **Never touch** `output/`, `logs/`, `tests/*.json`, or `tests/*.tmp`
   runtime files.
6. **No fix-forward.** If a test fails, revert the step and report. Do not
   patch unrelated code to make it pass.
7. **No reformatting inside a move.** Preserve whitespace, comments, and
   typos. Cleanup is a separate step.
8. **Maximum 3 files per migration step:** the new module, the source module,
   and (only when listed) one test file.
9. **Stop if a new module would exceed 200 lines.** Report instead of
   improvising a split.
10. **One local commit per approved step**, message
    `refactor(S07): move constants to config`. Never push.
11. **Inside `src/calc/`, import siblings, never the root `calculator` or
    `task_runner`.** Root shims may import the package; the package must never
    import the shims, or the final removal creates a cycle.

Path constants stay CWD-relative (`Path("output/...")`) during the whole
migration. Do not "fix" them to repo-absolute paths.

---

## 3. The universal move recipe

Repeat these six actions for every class move. The example moves
`Calculation`; later steps use the same recipe with different names.

### Action 1 — create the target module

Create the file with only:

```python
"""<one-line purpose>."""

<only the imports the moved code needs>

<the class copied verbatim>
```

Do not add helpers, docstrings, type fixes, or renames.

### Action 2 — delete the original block

Delete only the class/function block from the source file. Leave every other
line exactly where it was.

### Action 3 — re-export from the source file

Add one import near the other imports in the source file:

```python
from src.calc.domain.models import Calculation  # re-exported for compatibility
```

This keeps `from calculator import Calculation` working for the old tests and
for `task_runner.py`.

### Action 4 — prove the name still resolves

```bash
conda run -n ml python -c "from calculator import Calculation; print(Calculation)"
```

Expected: the class prints, no traceback.

### Action 5 — run the full suite

```bash
conda run -n ml python -m unittest -v test_calculator.py test_runner.py
```

Expected: `OK`, and `Ran N tests` where **N is the same number as the previous
step**. Until new tests are added, N stays 63.

### Action 6 — report and stop

Report the files changed, the diffstat, the test count, and wait.

### Why this order is safe

Each move is a leaf-first move:

```text
models (no dependencies)
  → operations, history (use models)
    → formatting (no dependencies)
      → app mixins (use models/history)
        → app class (uses all of the above)
```

A class is only moved after every name it uses already exists in its new home.

### 3.1 Graph-verified facts (codebase-memory-mcp)

The repo is indexed as `home-gk-indus-calculator` (389 nodes, 1,188 edges,
0 import cycles). These facts were read from the graph, not guessed:

| Class | Verified range | Size |
| --- | --- | ---: |
| `Calculator` | `calculator.py:29-105` | 77 |
| `History` | `calculator.py:107-208` | 102 |
| `CalculatorApp` | `calculator.py:210-480` | 271 |
| `ScientificCalculator` | `task_runner.py:33-123` | 91 |
| `JobState` + `Job` | `task_runner.py:127-148` | 22 |
| `Utils` | `task_runner.py:150-185` | 36 |
| `JobManager` | `task_runner.py:187-391` | 205 |
| `Worker` | `task_runner.py:392-429` | 38 |
| `TaskRunnerApp` | `task_runner.py:432-679` | 248 |

Confirmed inheritance: `ScientificCalculator → Calculator` and
`TaskRunnerApp → CalculatorApp`. No cycles exist today; re-check after every
wave with `get_architecture(aspects=["cycles"])`.

**Overrides that must survive the move.** `TaskRunnerApp` overrides exactly:
`__init__`, `_make_calculator`, `_display_result`, `_exit`, `handle_command`,
`__del__`. `ScientificCalculator` overrides `_validate_output` **and**
`_validate_number` (both confirmed by `OVERRIDE` edges), in addition to
replacing the operation/validation tables. Move both classes verbatim; never
flatten an override into the base class.

**Highest fan-in methods — signatures are frozen:**
`JobManager.get` and `JobManager.submit` (16 callers each),
`History.load` (13), `Calculator.calculate` (9). A move may not rename, add
defaults to, or reorder their parameters.

**Dynamic dispatch trap.** `_memory_store`, `_show_workers`, and
`_handle_batch` have **zero** static callers because they are stored as bound
methods in `app_handlers` / `task_handlers`. Never delete one because the graph
says it is unused. They must remain findable through `self` after the mixin
move.

**Cross-mixin dependency.** `TaskRunnerApp._validate_submit`,
`_handle_submit`, and `_handle_batch` call `self._detect_numeric_type` from
`CalculatorApp`. That is why S16 (parsing mixin) must land before S27/S28
(runner handlers), and why the MRO in S27 must keep `OperandParserMixin`
reachable.

**Safe view split.** `JobManager.show_jobs` is called only by
`TaskRunnerApp._show_jobs` and two tests, so S24 is a low-risk move.

---

## 4. Verification and reporting

### 4.1 Before starting a step

```bash
git status --porcelain
git diff --stat
```

Only the files listed for that step may be modified. Anything else means stop.

### 4.2 Commands used below

| Code | Command |
| --- | --- |
| `T` | `conda run -n ml python -m unittest -v test_calculator.py test_runner.py` |
| `T-discover` | `conda run -n ml python -m unittest discover -s tests -t . -v` |
| `S-calc` | `printf 'add 4 5\nhistory\nstats\nms\nmr\nmc\nquit\n' \| conda run --no-capture-output -n ml python calculator.py` |
| `S-runner` | `printf 'submit add 4 5\nresult 1\nquit\n' \| conda run --no-capture-output -n ml python task_runner.py` |
| `L` | `ruff check <changed files>` (informational; same rule codes as baseline) |
| `SIZE` | `find src tests -name '*.py' -not -path '*/__pycache__/*' -exec wc -l {} +` |

Pass condition for `T` / `T-discover`: final line `OK`, and the `Ran N tests`
number equals the previous step's number unless the step adds tests.

### 4.3 Report template

```text
Step S07 — done
Changed: 2 files (src/calc/infra/config.py new, calculator.py)
Diffstat: 2 files changed, 6 insertions(+), 2 deletions(-)
Tests: Ran 63 tests — OK
Smoke: <one line of output>
Max touched module: 14 lines
Waiting for: ok S07
```

### 4.4 Rollback

If the step was not committed yet:

```bash
git restore --source=HEAD --staged --worktree <listed files>
rm -f <new files created in this step>
```

If it was committed after approval:

```bash
git revert --no-edit <commit>
```

---

## 5. Step queue

Each row is one approval gate. `—` means no new file.

### Wave 0 — guardrails (no structure change)

| # | Change | Files | Verify | Pass |
| --- | --- | --- | --- | --- |
| S01 | Record baseline: commit, test output, ruff codes, help output to `/tmp/opencode/` | — | `T`, `L` | both saved |
| S02 | `.gitignore`: remove `tests/*`; ignore only `tests/**/*.json`, `tests/**/*.json.*`, `tests/**/*.tmp`; add `tmp/` | `.gitignore` | `git check-ignore -v tests/probe.py` → empty; `git check-ignore -v tmp/probe` → match | as expected |
| S03 | `TEST_DIR = Path("tmp/concurrency")`; `fresh_test_dir()` uses `mkdir(parents=True, exist_ok=True)` | `test_concurency.py` | `conda run -n ml python -m py_compile test_concurency.py`; `conda run -n ml python -c "import test_concurency as t; print(t.TEST_DIR)"` | `tmp/concurrency` |
| S04 | Move `tests/*.json` and `tests/*.tmp` to `tmp/legacy/` | `tests/`, `tmp/` | `ls -A tests`; `T` | tests empty/clean, 63 OK |
| S05 | Makefile: `PYTHON ?= python3` (no `python` on PATH here); `test` runs both test modules | `Makefile` | `make test` | 63 OK |

### Wave 1 — package skeleton and config

| # | Change | Files | Verify | Pass |
| --- | --- | --- | --- | --- |
| S06 | Create six empty `__init__.py` files under `src/`, `src/calc/`, `domain/`, `infra/`, `apps/`, `jobs/` | 6 new files | `conda run -n ml python -c "import src.calc.domain, src.calc.infra, src.calc.apps, src.calc.jobs"`; `T` | import OK, 63 OK |
| S07 | Move `DATA_FILE`, `LOG_FILE` to `config.py`; `calculator.py` imports them | `infra/config.py`, `calculator.py` | `T`, `S-calc` | 63 OK, same output |
| S08 | Move `JOBS_FILE`, `NUM_WORKERS`, `DEFAULT_DIGIT_LIMIT` to `config.py`; `task_runner.py` imports them | `infra/config.py`, `task_runner.py` | `T`; `conda run -n ml python -c "from task_runner import DEFAULT_DIGIT_LIMIT, NUM_WORKERS, JOBS_FILE"` | 63 OK, names resolve |

### Wave 2 — calculator domain

Use the recipe in section 3 for each row.

| # | Move | New file | Re-export from | Verify |
| --- | --- | --- | --- | --- |
| S09 | `Calculation` | `domain/models.py` | `calculator.py` | `T`, `conda run -n ml python -c "from calculator import Calculation"` |
| S10 | `Calculator` | `domain/operations.py` | `calculator.py` | `T` |
| S11 | `History` | `domain/history.py` | `calculator.py` | `T` |
| S12 | `JsonFormatter` | `infra/formatting.py` | `calculator.py` | `T`, `S-calc` |

After S12, `calculator.py` contains only `CalculatorApp` plus imports and the
`__main__` block. Do not move `CalculatorApp` yet.

### Wave 3 — remove hidden global dependencies (before moving apps)

This wave exists because `test_calculator.py` and `test_concurency.py`
monkeypatch `calculator.DATA_FILE` / `LOG_FILE`. Those patches stop working
once `CalculatorApp` leaves `calculator.py`, so the dependency is removed
first, while the class is still in place.

| # | Change | Files | Verify | Pass |
| --- | --- | --- | --- | --- |
| S13 | `CalculatorApp.__init__(self, data_file=None, log_file=None)`; resolve defaults at construction; logger uses `self.log_file`. Update `TestCalculatorApp` to pass `data_file=`/`log_file=` and delete the monkeypatch block | `calculator.py`, `test_calculator.py` | `T`, `S-calc` | 63 OK, same output |
| S14 | `TaskRunnerApp.__init__(self, data_file=None, log_file=None)` passes through; update `test_concurency.py` to pass `data_file=`/`log_file=` and delete the patch + unused `import calculator` | `task_runner.py`, `test_concurency.py` | `T`; `conda run -n ml python -m py_compile test_concurency.py` | 63 OK |

S13 touches a test file on purpose. Show the test diff in full before running
it. No assertion may change; only how the temp paths are supplied.

### Wave 4 — calculator app split

Move methods into mixins **while the class stays in `calculator.py`**. This
keeps every step small.

| # | Move | New file | Verify |
| --- | --- | --- | --- |
| S15 | The 17-entry `command_info` dict → `CALCULATOR_COMMANDS`; `__init__` uses `dict(CALCULATOR_COMMANDS)` | `apps/commands.py` | `T`, `S-calc`, diff `help` output vs S01 baseline |
| S16 | `_validate_input`, `_convert_one`, `_convert_args`, `_detect_numeric_type` → `OperandParserMixin`; `class CalculatorApp(OperandParserMixin)` | `apps/parsing.py` | `T`, `S-calc` (invalid-number cases) |
| S17 | `_help`, `_command_help`, `_print_history`, `_print_stats`, `_clear_history`, `_memory_store`, `_memory_recall`, `_memory_clear` → `CalculatorHandlersMixin`; add it to the bases | `apps/calculator_handlers.py` | `T`, `S-calc` |
| S18 | Move `CalculatorApp` → `apps/calculator_app.py`; `calculator.py` imports and re-exports it | `apps/calculator_app.py` | `T`, `S-calc`, `SIZE` |

For S16/S17, the mixin must not define `__init__`, `handle_command`, or
`_exit`. Those stay on `CalculatorApp`, because `TaskRunnerApp` overrides them
and calls `super()`.

If `apps/calculator_app.py` is over 200 lines, stop and report; do not split
further without approval.

### Wave 5 — runner domain and jobs

| # | Move / change | New file | Re-export from | Verify |
| --- | --- | --- | --- | --- |
| S19 | `ScientificCalculator` (including both `_validate_output` and `_validate_number` overrides); keep `sys.set_int_max_str_digits(0)` at module import | `domain/scientific.py` | `task_runner.py` | `T`, `S-runner` |
| S20 | `JobState`, `Job` (append to models) | `domain/models.py` | `task_runner.py` | `T` |
| S21 | `Utils` → `ResultFormatter`, keep `formate_msg()` and `Utils = ResultFormatter` | `infra/formatting.py` | `task_runner.py` | `T` |
| S22 | `JobNotFoundError`, `InvalidJobError` | `jobs/errors.py` | `task_runner.py` | `T` |
| S23 | `JobManager(jobs_file=None)` resolves `JOBS_FILE` at construction; log `self.manager.jobs_file` instead of the global; `TaskRunnerApp(jobs_file=None)` passes it through; update concurrency script | `task_runner.py`, `test_concurency.py` | `T` | 63 OK |
| S24 | `show_jobs` → `JobViewsMixin`; `class JobManager(JobViewsMixin)`; keep the returned string byte-identical (two tests assert it) | `jobs/views.py` | — | `T` |
| S25 | Move `JobManager` (now ~175 lines) | `jobs/manager.py` | `task_runner.py` | `T`, `S-runner` |
| S26 | Move `Worker` | `jobs/worker.py` | `task_runner.py` | `T`, `S-runner` |

S23 changes one log line from `JOBS_FILE` to the actual path. If any test
asserts the old text, stop and report before editing the test.

If `jobs/manager.py` is still over 200 lines after S24, move
`_init_file_logger` to `infra/logging_setup.py` as step S25b. Do not invent a
different split.

### Wave 6 — runner app split

| # | Move / change | New file | Verify |
| --- | --- | --- | --- |
| S27 | `_validate_submit`, `_handle_submit`, `_handle_result`, `_show_jobs`, `_show_workers`, `validate_request` → `RunnerHandlersMixin`; add to bases **after** `CalculatorApp` | `apps/runner_handlers.py` | `T`, `S-runner` |
| S28 | `_read_batch_file`, `_handle_batch` → `BatchMixin`; add to bases | `apps/runner_batch.py` | `T`, batch smoke from `sums.txt` |
| S29 | Move `TaskRunnerApp` → `apps/runner_app.py`; `task_runner.py` imports it | `apps/runner_app.py` | `T`, `S-runner`, `SIZE` |
| S30 | Add `num_workers: int \| None = None`; default `NUM_WORKERS`; reject `< 1`; build `range(1, num_workers + 1)` | `apps/runner_app.py` | `T`; `conda run -n ml python -c "import inspect; from src.calc.apps.runner_app import TaskRunnerApp; print(inspect.signature(TaskRunnerApp.__init__))"` |

MRO for S27/S28:

```python
class TaskRunnerApp(CalculatorApp, RunnerHandlersMixin, BatchMixin):
```

`TaskRunnerApp` keeps `__init__`, `handle_command`, `_exit`, `_display_result`,
`_make_calculator`, `_load_manager`, `start_worker`, `__del__`.

### Wave 7 — tests

From S31 onward, `T` becomes `T-discover`.

| # | Change | Files | Verify |
| --- | --- | --- | --- |
| S31 | Create `tests/__init__.py`; copy `test_calculator.py` to `tests/test_calculator.py` unchanged; delete root copy | 2 new files, root file | `T-discover` |
| S32 | Copy `test_runner.py` to `tests/test_runner.py` unchanged; delete root copy | `tests/test_runner.py`, root file | `T-discover` |
| S33 | `TestCalculatorData` → `tests/data/calculator_cases.py`; add `tests/data/__init__.py`; root `test_data.py` imports it | 2 new files, `test_data.py` | `T-discover` |
| S34 | `ScientificCalculatorData` → `tests/data/scientific_cases.py`; root `test_data.py` imports it | 1 new file, `test_data.py` | `T-discover` |
| S35 | `JobManagerData`, `UtilsData` → `tests/data/job_fixtures.py`; update test imports to `from tests.data import ...`; delete root `test_data.py` | 2 files + tests | `T-discover` |
| S36 | `TestCalculator` → `tests/test_operations.py` | 2 files | `T-discover` |
| S37 | `TestHistory` → `tests/test_history.py` | 2 files | `T-discover` |
| S38 | Rename remaining `tests/test_calculator.py` → `tests/test_calculator_app.py` | 1 file | `T-discover` |
| S39 | `TestUtils` → `tests/test_formatting.py` | 2 files | `T-discover` |
| S40 | `TestWorker`: initialization + execute + multiple jobs + shutdown tests → `tests/test_worker.py` | 2 files | `T-discover` |
| S41 | Remaining `TestWorker` concurrency tests → `tests/test_worker_concurrency.py` | 2 files | `T-discover` |
| S42 | `TestJobManager`: submit/get/state/finish/fail/show tests → `tests/test_job_manager.py` | 2 files | `T-discover` |
| S43 | Remaining persistence/recovery tests → `tests/test_job_persistence.py` | 2 files | `T-discover` |
| S44 | `TestCalculator` (scientific) → `tests/test_scientific.py` | 2 files | `T-discover` |
| S45 | `TestTaskRunnerApp` + `_IsolatedTaskRunnerApp` → `tests/test_runner_app.py` | 2 files | `T-discover` |
| S46 | Rename `test_concurency.py` → `tests/manual_concurrency.py`; keep the `__main__` block; discovery must skip it | 1 file | `T-discover`; `conda run -n ml python tests/manual_concurrency.py` not run |

Rules for wave 7:

- Move test classes verbatim. Do not rewrite assertions.
- If a target file would exceed 200 lines, split the **test methods** listed in
  the row into a new file; never drop a test.
- `Ran N tests` must stay the same from S31 through S46.
- Test imports stay `from calculator import ...` / `from task_runner import ...`
  until S52. The root modules still exist.
- Until S35, the old root `test_data.py` re-exports every moved data class, so
  the subclass and old imports keep working. Append each moved class to
  `tests/data/__init__.py` in the same step.
- When a test class is split across two files, duplicate its `setUp` and
  `tearDown` into both files. Do not import the old test module from the new
  one.

### Wave 8 — CLI and entrypoints

| # | Change | Files | Verify |
| --- | --- | --- | --- |
| S47 | `src/cli.py` with `default_worker_count()`, `positive_int()`, `build_parser()`; `tests/test_cli.py` covers no flag, `--worker`, `--worker 2`, `--worker 0` | 2 new files | `T-discover`; `conda run -n ml python -c` parser checks |
| S48 | `main()` dispatch: no flag → `CalculatorApp().run()`, flag → `TaskRunnerApp(num_workers=n).run()`; tests mock both classes | `src/cli.py`, `tests/test_cli.py` | `T-discover`; mocks called once |
| S49 | Root `main.py` and `src/main.py` wrappers; `src/main.py` inserts repo root in `sys.path` before importing `src.cli` (that import needs `# noqa: E402`) | 2 new files | `conda run --no-capture-output -n ml python main.py --help`, same for `src/main.py` and `-m src.main` — all exit 0 |

### Wave 9 — cleanup and enforcement

| # | Change | Files | Verify |
| --- | --- | --- | --- |
| S50 | Fill `src/calc/__init__.py` with the public re-exports (classes, `Utils`, errors, `DEFAULT_DIGIT_LIMIT`, `NUM_WORKERS`, `JOBS_FILE`, `DATA_FILE`, `LOG_FILE`) | 1 file | `conda run -n ml python -c "from src.calc import Calculator, History, Calculation, CalculatorApp, ScientificCalculator, TaskRunnerApp, JobManager, Worker, JobState, Job, Utils, JobNotFoundError, DEFAULT_DIGIT_LIMIT"` |
| S51 | Makefile: `run` → `$(PYTHON) main.py`, `run-worker` → `$(PYTHON) main.py --worker`, `test` → discovery, `lint` → `ruff check src tests main.py` | `Makefile` | `make test` |
| S52 | Update test imports to `src.calc`; verify | test files | `T-discover` |
| S53 | Remove root `calculator.py` / `task_runner.py` (or keep 5-line shims — see decisions); record deviation in `docs/violations/` if removed | 2 files + doc | `T-discover`, `SIZE`, `git ls-files '*.py'` |
| S54 | `tests/test_structure.py`: every `src/` and `tests/` module ≤ 200 lines; no root calculator/task_runner/test files; import surface exists | 1 file | `T-discover` |
| S55 | Final: full suite, ruff, both entrypoints, both worker counts, README | — | section 7 |

---

## 6. Steps that need extra care

| Step | Why | Extra check |
| --- | --- | --- |
| S13 | Edits a test file | Show full test diff; assertion count must be unchanged |
| S18 | Moves the main app class | Run `S-calc` and compare with S01 baseline output |
| S23 | Changes a default argument and a log line | Grep tests for `JOBS_FILE` first; stop if asserted |
| S25 | Moves `JobManager` | Run `T` twice; persistence tests use temp dirs |
| S29 | Moves `TaskRunnerApp` | Run `S-runner`; `quit` must join workers and save |
| S40–S43 | Splits concurrency-heavy tests | Keep every test; only file boundaries change |
| S53 | Deletes the documented deliverables | Requires the deviation decision first |

---

## 7. Final definition of done

```bash
conda run -n ml python -m unittest discover -s tests -t . -v
ruff check src tests main.py
find src tests -name '*.py' -not -path '*/__pycache__/*' -exec wc -l {} +

conda run --no-capture-output -n ml python main.py --help
conda run --no-capture-output -n ml python src/main.py --help
conda run --no-capture-output -n ml python -m src.main --help

printf 'add 4 5\nquit\n' | conda run --no-capture-output -n ml python main.py
printf 'submit add 4 5\nresult 1\nquit\n' | conda run --no-capture-output -n ml python main.py --worker 2
```

Graph check (codebase-memory-mcp), after re-indexing:

```text
index_repository(repo_path="/home/gk/indus/calculator", mode="fast")
get_architecture(project="home-gk-indus-calculator",
                 aspects=["cycles", "dependencies", "hotspots"], format="json")
check_index_coverage(project="home-gk-indus-calculator",
                     paths=["calculator.py", "task_runner.py"], diagnostics="full")
```

Expected: `cycles_total = 0`, `Calculator` and `History` still resolve, and no
class loses an inbound edge because of the move.

Done means:

- every `src/` and `tests/` Python file is ≤ 200 lines;
- no `calculator.py`, `task_runner.py`, or `test_*.py` in the repo root;
- `python main.py` starts the calculator;
- `python main.py --worker` uses `max(1, cpu_count() - 1)`;
- `python main.py --worker 3` starts exactly three workers;
- all original 63 test assertions still exist and pass;
- messages, JSON keys, job states, and shutdown behavior are unchanged;
- the codebase-memory graph still reports `0` cycles and the expected
  `INHERITS` edges (`ScientificCalculator → Calculator`,
  `TaskRunnerApp → CalculatorApp`).

---

## 8. Decisions needed before S01

1. **Commit cadence:** one local commit per approved step (recommended), or no
   commits until the end?
2. **Root modules:** delete `calculator.py` / `task_runner.py` at S53 with a
   documented deviation (your stated preference), or keep them as 5-line
   re-export shims so TR-1/TR-4 still pass?
3. **Gate cadence:** stop after every step (as requested), or allow one gate
   per wave for the mechanical test-splitting steps?
4. **Package name:** `src/calc/` (recommended) or `src/calculator/`?
5. **200-line rule:** applies to test modules too (recommended), or only to
   `src/`?
