## Project structure

- `src/calc/domain/` — `Calculator`, `ScientificCalculator`, `History`, `Calculation`, `Job`, `JobState`
- `src/calc/infra/` — `config`, `formatting`, `JsonFormatter`, `ResultFormatter`/`Utils`
- `src/calc/apps/` — `CalculatorApp`, `TaskRunnerApp`, `OperandParserMixin`, `CalculatorHandlersMixin`, `RunnerHandlersMixin`, `BatchMixin`, `CALCULATOR_COMMANDS`
- `src/calc/jobs/` — `JobManager`, `JobViewsMixin`, `Worker`, `JobNotFoundError`, `InvalidJobError`
- `src/calc/__init__.py` re-exports the public API; every module ≤ 200 lines; `main.py` / `src/main.py` entrypoints
- `python main.py` starts the calculator; `python main.py --worker` uses `max(1, cpu_count()-1)` workers; `python main.py --worker N` uses exactly N (reject N<1)

# CLI- Calculator & Multithreaded Calculator

## Goal

This project mainly splited into single threaded and multithreaded implementation.
Project 1 convers most of base implementation and project 2 covers implementaion of race condition free multithreaded operation inherited from project 1.



## How to Run

From the project root directory:

- Simple calculator: `python main.py` (or `python main.py simple`, or `make run`)
- Scaled multithreaded calculator: `python main.py scaled` (or `make run-worker`)
- Run unit tests: `make test` (or `python -m unittest discover -s tests -t . -v`)

### CLI- Calculator


Calculator CLI was build based on project requirement [Docs](docs/requirements/project-1.md).


Here is the simplest example on how to use this program.

1. Used python version `Python 3.12.14` 
2. Run the script by running.
```shell
(ml) gk@jarvis:~/indus/calculator$ python main.py 
Loaded 41 past calculations from output/calculator_data.json
Python Calculator — type 'help' for commands
> 
```
3. Use `help` to understand how to use commands to perform operation.
```shell
> help
add : Add two numbers
sub : Subtract two numbers 
mul : Multiply two numbers 
div : Divide two numbers 
pow : Raise a number to a power 
mod : Find the remainder of a division 
sqrt : Calculate the square root of a number 
abs : Calculate the absolute value of a number 
help : Show this help message 
exit : Exit the calculator 
ms : Store the last result in memory 
mr : Recall the value from memory 
mc : Clear the memory 
history : Show the history of calculations 
stats : Show statistics about the history 
clear : Clear the history of calculations 
quit : Exit the calculator 
```
4. Use `help <command>` to see example
```shell
> help add
add : Add two numbers 
Example: 
> add 1 3 
> 4
> 
```
5. Use `<command> <operand>` to perfomr operation
```shell
> add 2 3
5
> 
```
6. To run test you can use.

```shell
python -m unittest discover -s tests -t . -v
```
Result should come like this

```shell
Ran 73 tests

OK
```


#### Changes Done Against Requirement With Review

1. These changes were taken permission from Sai to improve code quality and correctness with implementation.
2. I have documeneted those things in [doc](docs/violations/project-1.md)

### Multithreaded Calculator

Multithreaded Calculator CLI was build based on project requirement [Docs](docs/requirements/project-2.md).


Here is the simplest example on how to use this program.

1. Used python version `Python 3.12.14` 
2. Run the script by running:
```shell
(ml) gk@jarvis:~/indus/calculator$ python main.py scaled
Loaded 104 past calculations from output/calculator_data.json
Loaded 110 past jobs from output/jobs.json
Python Calculator — type 'help' for commands
> 
```
3. Use `help` to understand how to use commands to perform operation.
```shell
> help
add : Add two numbers
sub : Subtract two numbers 
mul : Multiply two numbers 
div : Divide two numbers 
pow : Raise a number to a power 
mod : Find the remainder of a division 
sqrt : Calculate the square root of a number 
abs : Calculate the absolute value of a number 
help : Show this help message 
exit : Exit the calculator 
ms : Store the last result in memory 
mr : Recall the value from memory 
mc : Clear the memory 
history : Show the history of calculations 
stats : Show statistics about the history 
clear : Clear the history of calculations 
quit : Exit the calculator 
fact : Calculate factorial of n
primes : Count primes <= n and largest prime
fib : Calculate nth Fibonacci number
submit : Submit a calculation as background job
batch : Submit calculations from a file
jobs : List all background jobs
result : Show the result of a background job
workers : Show status of worker threads
> 

```
4. Use `help <command>` to see example
```shell
> help submit
submit : Submit a calculation as background job 
Example: 
> submit primes 2000000 
> Job 1 queued
> 
```
5. Use `<command> <operand>` to perfomr operation
```shell
> submit primes 2000
Job 111 queued
```
6. To run test you can use.

```shell
python -m unittest discover -s tests -t . -v
```
Result should come like this

```shell
Ran 73 tests

OK
```
7. submit batch by writing all operations every new line.
syntax of the batch file
```txt
<operation> <operand 1> <operand 2>
<operation> <operand 1>
```

Ex:
```txt
primes 1223
```
```txt
add 123 213
```
In Cli use this command

```shell
> batch sums.txt
Queued 27 jobs (274-300). Skipped 2 invalid lines:
  line 1: 'last' is not allowed in batch files
  line 30: Unknown command 'fly'
> 
```

#### How Multithreading works in python

In standard Python, multithreading runs in a single-threaded manner where the interpreter rapidly switches context between threads. This creates the visual effect or illusion that multiple tasks are running simultaneously and keeps the program feeling responsive, even though the GIL (Global Interpreter Lock) blocks true parallel execution of Python code.

The reason Python has the GIL comes down to memory management. Every object in Python has a reference counter that tracks how many places in memory are referencing it. Whenever we access an object or update shared state, Python updates that reference count. If two threads modified the reference counter at the same time, it could corrupt Python's internal state and crash the program. To prevent that, Python added the GIL so the lock is held whenever internal state or bytecode is being executed.

Before the free-threaded version of Python, the standard way to bypass the GIL for CPU-bound work was to use multiprocessing, since each process runs its own separate Python interpreter with its own GIL. With the newer free-threaded Python builds, this GIL bottleneck is finally being solved.

#### What is Race Conditions? and How to Fix it? 

A race condition happens when  two or more processes or threads access and modify the same data at the same time, making the final result depend on which one finishes first. Data might be object, variables, data structures, files, etc.

Ex:
let's take example of bank account balance variable 'balance' with value 20. 
There is 2 thread working on incrementing and decrementing.
Thread 1:
  read balance (20)
  balance = balance + 1 (21)
Thread 2:
  read balance (20) 
  balance = balance - 1 (19) 


Final balance will be 19 instead of 20 due to overlapping of time.

To avoid this we will use lock (wait for one thread to read and update and then release lock)

Thread 1:
  lock.acquire()
  read balance (20)
  balance = balance + 1 (21)
  lock.release()
Thread 2:
  lock.acquire()
  read balance (21)
  balance = balance - 1 (20)
  lock.release()

Final balance will be 20

#### Race Condition Exercise Observation

At first, when I ran the test with very light computation tasks and no lock, nothing crashed and all the results came out correctly. 

When I looked up why no issue showed up, I learned that Python's thread context-switch interval can be configured and tested again with heavier computation. 

After reducing the switch interval and increasing the workload, the problem immediately showed up: both the submit threads and worker threads crashed with RuntimeError: dictionary changed size during iteration inside the save method, because one thread was reading through the shared jobs dictionary while another was adding new jobs to it. With the lock enabled, every one of the 10 runs finished cleanly with 100 stored jobs and 100 history entries. This also taught me that Python threads are mainly useful for network calls or I/O tasks with very little computation, while shared state always needs a lock.

How to run the manual concurrency test (`tests/manual_concurrency.py`):

```shell
# Run 10 times with locks enabled
python3 -B -m tests.manual_concurrency

# Run 10 times with locks disabled
python3 -B -m tests.manual_concurrency --nolock
```

```shell
RuntimeError: dictionary changed size during iteration
  File "/home/gk/indus/calculator/src/jobs/jobhelper.py", line 38, in submit
    self.save()
RuntimeError: dictionary changed size during iteration
    for job_id, job in self.jobs.items()
  File "/home/gk/indus/calculator/src/jobs/jobhelper.py", line 38, in submit
    for job_id, job in self.jobs.items()
  File "/home/gk/indus/calculator/src/jobs/jobhelper.py", line 108, in save
    self.save()
RuntimeError: dictionary changed size during iteration
  File "/home/gk/indus/calculator/src/jobs/jobhelper.py", line 108, in save
    for job_id, job in self.jobs.items()
    self.save()
                       ^^^^^^^^^^^^^^^^^
RuntimeError: dictionary changed size during iteration
  File "/home/gk/indus/calculator/src/jobs/jobhelper.py", line 108, in save
    for job_id, job in self.jobs.items()
    for job_id, job in self.jobs.items()
                       ^^^^^^^^^^^^^^^^^
  File "/home/gk/indus/calculator/src/jobs/jobhelper.py", line 108, in save
                       ^^^^^^^^^^^^^^^^^
RuntimeError: dictionary changed size during iteration
                       ^^^^^^^^^^^^^^^^^
                       ^^^^^^^^^^^^^^^^^
RuntimeError: dictionary changed size during iteration
    for job_id, job in self.jobs.items()
RuntimeError: dictionary changed size during iteration
                       ^^^^^^^^^^^^^^^^^
RuntimeError: dictionary changed size during iteration
RuntimeError: dictionary changed size during iteration
    for job_id, job in self.jobs.items()
                       ^^^^^^^^^^^^^^^^^
RuntimeError: dictionary changed size during iteration
run 10: jobs stored: 100/100, duplicate ids: 0, done: 4, failed: 0, stuck: 96, history: 4, all_finished_in_time: False
```



## Concerns About Using LLM / Google AI Summary.


The main goal is to understand concepts and gets some grasp on writing code faster without any use of external provider (which will gradually increase on experince in writting code).

But until there is practical application with real word use case there would no value by just learning these concepts. That's why these tow project given.

I will be stright forword accepts use of LLM or Any AI Summay for mainly learning the intent and syntax correctly.

Most of things are manually written / copied syntax from google, stack overflow. Those things i have tried to write it out in docs as well small testing with implementation was initially done in this repo [concurrency](https://github.com/ganeshkumar-indusvision/concurrency).




