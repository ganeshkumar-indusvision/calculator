# Proposal 2 — rename `infra`/`domain`, `utils/`, `config/`, single `AtomicWriter`, separate logging, calculator split

Status: **iteration only. NOTHING executed. No source edits. No comments added. No `main.py` change. No behavior change. No commits.**
Baseline = finished **S01–S55 + no S25b**, `src/calc/{domain,infra,apps,jobs}`, `T-discover` `Ran 73 tests OK`, **0 cycles** (codebase-memory-mcp).

You said: **`infra` and `domain` are shitty names**; **rename folder name(s)**; **`utils` in a `utils/` folder**; **config in a `config/` folder**; **single write class**; **logger separate module + its config**; **calculator separate, scientific separate**; **weird naming + method placement**; **move all this to a differed (different) folder**. 

**No logic change; no comments; verbatim bodies; compat aliases.**

---

## 1. Current `src/calc` (verified on disk + codebase-memory-mcp)

```
src/calc/
  __init__.py
  apps/    calculator_app.py runner_app.py commands.py parsing.py calculator_handlers.py runner_handlers.py runner_batch.py
  domain/  operations.py scientific.py history.py models.py          # "domain"  ← you flagged
  infra/   config.py formatting.py                                    # "infra"   ← you flagged
  jobs/    manager.py worker.py views.py errors.py
```

---

## 2. Proposal-2 target `src/calc` (different folders; no `infra/`, no `domain/`)

```
src/calc/
  __init__.py                       # public re-exports (S50) + aliases
  apps/                             # keep name (not flagged)
  jobs/                             # keep name
  core/                             # WAS `domain/`          ← rename
    __init__.py
    calculator.py                   # Calculator              (WAS domain/operations.py)
    scientific.py                   # ScientificCalculator    (WAS domain/scientific.py)
    history.py                      # History                 (WAS domain/history.py)  save→AtomicWriter
    models.py                       # Calculation, Job, JobState  (WAS domain/models.py)
  utils/                            # WAS `infra/formatting` + `infra/atomic` + `infra/logging*` ; `utils` folder
    __init__.py
    formatting.py                   # ResultFormatter + Utils + format_msg + formate_msg + check_digit + add_digit_words
    writer.py                       # single write class AtomicWriter
    logging_setup.py                # JsonFormatter + configure_app_logger + configure_worker_logger + levels
  config/                           # WAS `infra/config.py` ; `config` folder
    __init__.py
    __init__.py-contents:           # DATA_FILE LOG_FILE JOBS_FILE NUM_WORKERS DEFAULT_DIGIT_LIMIT
```

`apps/` and `jobs/` stay; **`domain`→`core`**; **`infra` removed**, split into **`utils/` + `config/`**; **`Utils`/`ResultFormatter`→`utils/`**; **`AtomicWriter`→`utils/writer`**; **logging→`utils/logging_setup`**; **config→`config/`**. 

`src.calc` package name unchanged here; renaming `src.calc`→`src.calculator` is a **separate optional** note (not required by your `utils`/`config` ask). 

---

## 3. Exact move table (apply ONLY on your `go`; no comments)

### Folders
```
src/calc/domain/        → src/calc/core/
src/calc/domain/operations.py → src/calc/core/calculator.py   (optional rename; else core/operations.py)
src/calc/domain/scientific.py → src/calc/core/scientific.py
src/calc/domain/history.py    → src/calc/core/history.py
src/calc/domain/models.py     → src/calc/core/models.py

src/calc/infra/formatting.py::ResultFormatter (+Utils +formate_msg→format_msg +check_digit +add_digit_words)
                        → src/calc/utils/formatting.py
src/calc/infra/formatting.py::JsonFormatter
                        → src/calc/utils/logging_setup.py     (re-export src.calc.utils.formatting.JsonFormatter + src.calc.infra.formatting.JsonFormatter)
src/calc/infra/...atomic/writer... 
                        → src/calc/utils/writer.py::AtomicWriter   (single write class)
_logger/_calculator_logger_init → src/calc/utils/logging_setup.py::configure_app_logger
_init_file_logger            → src/calc/utils/logging_setup.py::configure_worker_logger

src/calc/infra/config.py → src/calc/config/__init__.py        (DATA_FILE LOG_FILE JOBS_FILE NUM_WORKERS DEFAULT_DIGIT_LIMIT)
# remove src/calc/infra/  entirely
```

### Import repoints (no logic change)
```
src.calc.domain.*            → src.calc.core.*
src.calc.domain.operations   → src.calc.core.calculator      (or core.operations)
src.calc.infra.formatting    → src.calc.utils.formatting     (ResultFormatter/Utils; JsonFormatter→utils.logging_setup +re-export)
src.calc.infra.config.*      → src.calc.config.*
src.calc.infra.logging_setup → src.calc.utils.logging_setup
src.calc.infra.writer        → src.calc.utils.writer
```
**Compat (optional shim packages):** `src/calc/domain/`→re-export `src.calc.core`, `src/calc/infra/`→re-export `src.calc.utils`+`src.calc.config`, `src.calc.infra.config`→`src.calc.config`, `src.calc.infra.formatting`→`src.calc.utils.formatting`, `src.calc.infra.atomic`→`src.calc.utils.writer`, **`Utils=ResultFormatter`**, **`formate_msg=format_msg`**, **`_calculator_logger_init=configure_app_logger`**, **`_init_file_logger=configure_worker_logger`**, **`src.calc.*`** unchanged re-exports. `T-discover`, `tests/test_structure.py`, `Makefile`, `main.py` repointed.

---

## 4. Single write class `AtomicWriter` (`src/calc/utils/writer.py`)

One class; pass/use anywhere; one shared atomic path.

```python
class AtomicWriter:
    def __init__(self, *, encoding="utf-8") -> None: ...
    def write_text(self, path, text) -> None
    def write_json(self, path, data, *, indent=2) -> None
    def write(self, path, payload, *, kind="json") -> None
```

`_atomic_replace`: `mkdir(parents=True, exist_ok=True)` (+create-on-failure fallback) → write `path.<thread_id>.tmp` → `os.replace` → `try/finally`; `except OSError` policy kept. 

- `JobManager.save` → `writer.write_json(...)`. (already atomic)
- `History.save` → `writer.write_json(...)`. **honest:** `History.save` currently **non-atomic**; unifying hardens it. JSON keys/messages unchanged.
- any method `writer.write_text`/`writer.write_json`. `JobManager.load` `.bak` quarantine rename **not** `AtomicWriter`.

---

## 5. Separate logging module + configuration (`src/calc/utils/logging_setup.py`)

`JsonFormatter` (was `infra.formatting`); `configure_app_logger` (was `CalculatorApp._calculator_logger_init`: `getLogger(f"{__name__}.{id(self)}")`,`INFO`,console `%(message)s`,`FileHandler(a)`,`JsonFormatter`,`mkdir`); `configure_worker_logger` (was `JobManager._init_file_logger`: `getChild("worker")`,`DEBUG`,`propagate=False`,`handlers.clear`,copy `FileHandler`); levels/handlers/`propagate`. `LOG_FILE`→`src.calc.config`. **Re-export `JsonFormatter`.**

---

## 6. Calculator separate; scientific separate

`src.calc.core.calculator.Calculator`; `src.calc.core.scientific.ScientificCalculator(Calculator)` (`fact/primes/fib`,`_validate_output`,`_validate_number`,`_check_*`,`localcontext`,`sys.set_int_max_str_digits(0)`,`scientific_operations`); `CalculatorApp` vs `TaskRunnerApp` vs `JobManager`/`Worker` separate. **No change**; `src.calc` re-exports `Calculator`,`ScientificCalculator`. **operation order, validation, `ROUND_FLOOR`, `Decimal`, exceptions, messages unchanged.**

---

## 7. Naming cleanup (rename + alias; no logic change; no comments)

- `infra`→gone; `domain`→`core`. `apps`,`jobs`,`utils`,`config`. 
- `ResultFormatter`; `Utils=ResultFormatter`; **`formate_msg`→`format_msg` + `formate_msg` alias**; `check_digit`,`add_digit_words`. 
- `OperandParserMixin`→`OperandParser`; `CalculatorHandlersMixin`→`CalculatorCommands`; `RunnerHandlersMixin`→`RunnerCommands`; `BatchMixin`→`BatchSubmission`; `JobViewsMixin`→`JobViews`; **+aliases**. 
- `_calculator_logger_init`→`configure_app_logger`; `_init_file_logger`→`configure_worker_logger`. 
- method order: `__init__`→public→`_private`→`__dunder__`. 
- **NOT fixed here (honest):** `_check_divisor(self,a:float,b=int|float)` `b=int|float` default-type bug (needs separate tested step); `formate_msg` kept via alias; no composition rewrite now.

---

## 8. What I need from you (not executing)

1. **`go`** to apply §3 as a new verified wave (one move per gate, **no commits**, **no comments**, `T-discover` + `SIZE` + `cycles=0` after each; copy→delete→re-export; **no logic change**; output/logs untouched), **or** keep iterating.
2. **Folder targets:** `domain`→`core` vs `domain`→`calc`/other; `infra`→(remove→`utils`+`config`) vs `infrastructure`; `src.calc`→`src.calculator` or keep `src.calc`; `operations.py`→`calculator.py`.
3. **`AtomicWriter` location** `utils/writer.py` vs `config`…; **`logging_setup` location**; **`JsonFormatter` location**.
4. Confirm **`P2-S06`** making `History.save` atomic (real hardening) vs strict verbatim no-op.
5. Confirm compat shim packages vs hard rename.
