# Lab 4: Semantic Kernel Service Wrapper with Function Chains

Avichal Trivedi, 24215206, B.Sc. Data Science and Artificial Intelligence (Hons.)

## Problem statement and objectives

Raw marks files are rarely clean. In practice they contain duplicate rows, "absent" typed where a number should be, impossible marks like 105 or -4, empty cells and extra spaces. Cleaning them by hand and then working out averages and a report takes time and is easy to get wrong. I built an automated workflow that does it in one call: load the file, clean it, calculate the results and write a performance report.

Objectives:
- write the steps as reusable native Python functions and register them as a Semantic Kernel plugin;
- build a service wrapper that runs one function or a whole chain, passing each output into the next function;
- validate every input, stop with a clear message when a step fails, and save every intermediate result.

Everything runs locally with native functions. No API key, LLM or paid service is used.

## Dataset

The data is made up. I generated it with a fixed random seed so that it has known problems and contains no real student's marks.

- `data/students_raw.csv`: 31 rows for 30 students with `student_id`, `name`, `attendance` (%) and marks out of 100 in five subjects. It contains these problems on purpose:
  - one duplicate row (S015);
  - two empty marks;
  - "absent" in place of a mark;
  - marks of 105 and -4;
  - a name with extra spaces.
- `data/students_small.csv`: a second, clean file with 8 students, to test a different input.
- `data/wrong_columns.csv` and `data/header_only.csv`: two broken files for the error tests.

## How to run

From the repository folder, after the setup in the main README:

```bash
pip install -r Lab4_SemanticKernel_FunctionChains/requirements.txt
cd Lab4_SemanticKernel_FunctionChains
python main.py                 # everything
python main.py single          # each function on its own
python main.py chain           # the full chain on both files
python main.py compare         # manual calls versus the chain
python main.py errors          # the error tests
```

## The functions (plugins/student_plugin.py)

Four native functions in the class `StudentDataPlugin`, each marked with `@kernel_function` and registered in the kernel as the plugin `StudentData`:

| Function | Input | What it does | Output |
|---|---|---|---|
| `load_data` | a file path | checks the file is a CSV, exists, is not empty and has all the columns; reads everything as text | JSON: records + log |
| `clean_data` | output of `load_data` | strips names, removes duplicate rows, turns text and marks outside 0 to 100 into missing values, fills missing marks with the subject median, and writes every change to the log | JSON: records + log |
| `calculate_results` | output of `clean_data` | average, category (Excellent from 80, Good from 65, Average from 50, else Needs support) and weakest subject per student; class average, subject averages and category counts | JSON: records + class summary + log |
| `generate_summary` | output of `calculate_results` | builds the final text report | plain text |

Every function takes text and returns text. Between steps the data is one JSON string: `{"records": [...], "log": [...]}`. Each step adds a line to the log, so the final report also shows what happened to the data on the way.

## Function chain

```mermaid
flowchart LR
    A[students_raw.csv] --> B[load_data]
    B -- "31 records as text" --> C[clean_data]
    C -- "30 clean records + log" --> D[calculate_results]
    D -- "results + class summary" --> E[generate_summary]
    E --> F[performance report]
    W[StudentAnalysisService] -. "kernel.invoke() for each step" .-> B & C & D & E
```

## Service wrapper (service_wrapper.py)

`StudentAnalysisService` holds the Semantic Kernel instance and the plugin. The rest of the program never touches the kernel directly. It uses three methods:

- `list_functions()`: the functions registered in the plugin.
- `run_function(name, **arguments)`:
  - runs one function through `kernel.invoke()`;
  - an unknown function name is caught before the kernel is called;
  - an error inside a function is turned into a `ChainError` that names the function and gives my own error message.
- `run_chain(steps, first_arguments, run_name)`:
  - runs the steps in order: the first step gets the file path, and every later step gets the previous output as its `data` argument;
  - prints one line per step and saves each step's output to `outputs/` (for example `raw_2_clean_data.json`);
  - stops at the first step that fails.

## Sample input and output

Input: `data/students_raw.csv`. The chain's progress lines (real output, from [outputs/run_log.txt](outputs/run_log.txt)):

```text
  step 1/4 load_data          -> 31 records, last log: load_data: read 31 rows and 8 columns from students_raw.csv
  step 2/4 clean_data         -> 30 records, last log: clean_data: 30 clean rows
  step 3/4 calculate_results  -> 30 records, last log: calculate_results: averages and categories for 30 students
  step 4/4 generate_summary   -> text report, 47 lines
```

Part of the final report ([outputs/raw_4_generate_summary.txt](outputs/raw_4_generate_summary.txt)):

```text
Students: 30    Class average: 67.15

Students per category:
  Excellent      4
  Good           15
  Average        8
  Needs support  3

Need support (average below 50):
  S002 Aditi     49.4, weakest: mathematics
  S014 Pranav    40.2, weakest: statistics
  S019 Sanya     47.6, weakest: python

Data processing log:
  - load_data: read 31 rows and 8 columns from students_raw.csv
  - clean_data: removed 1 duplicate row(s)
  - clean_data: S012 python = 105 is outside 0 to 100, treated as missing
  - clean_data: S012 python missing, filled with the subject median 68
  - clean_data: S009 dbms = 'absent' is not a number, treated as missing
  - clean_data: S009 dbms missing, filled with the subject median 67
  ...
```

The intermediate outputs of every step are in [outputs/](outputs/): `raw_*` for the messy file, `small_*` for the clean file and `compare_*` for the comparison run.

## Testing results

| Test | Result |
|---|---|
| each function run on its own (`single`) | works. `load_data` gives text values and `clean_data` turns them into numbers |
| full chain on the messy file | all 4 steps ran; 1 duplicate removed, 2 impossible marks, 1 text value and 2 empty cells handled |
| same chain on a different file | works with no changes (8 students, nothing to clean) |
| manual calls versus the chain | the same report from both (`True`). Times change from run to run: 13.7 ms by hand and 16.3 ms through the kernel in the saved run log, 22.6 ms and 18.8 ms in the screenshot run |
| file does not exist / not a CSV / wrong columns / header only | stopped at `load_data` with a clear message |
| steps in the wrong order (`load_data` then `calculate_results`) | stopped: "marks are still text; run clean_data first" |
| `generate_summary` before `calculate_results` | stopped: "input has no 'class_summary'" |
| plain text instead of JSON | stopped: "input is not valid JSON" |
| a function that does not exist | stopped before calling the kernel |

## Results and what I learned

- **The wrong-order test found a real bug.** When `calculate_results` got the output of `load_data` directly, it crashed with a pandas message: "dtype 'str' does not support operation 'mean'". My check only looked for missing values, and text marks are not "missing". I added a check that the marks are numbers, and the error now tells the user to run `clean_data` first.
- **Cleaning makes decisions for you.** I fill a missing or impossible mark with the subject median, so S020's -4 in mathematics became 67, which raises their average. The 105 was probably a typo for 100, but the code cannot know that. This is why every change is written to the log and shown in the report.
- **Semantic Kernel wraps errors.** An error raised inside my function comes out as a Semantic Kernel exception, and the kernel also prints its own "Function failed" message. I take the original message from the exception's cause and turn off the kernel's console logging, so each failure is reported once and clearly.
- **The kernel does not know the chain order.** `list_functions()` returns the functions in alphabetical order. The order of the chain lives only in my wrapper's list of steps.
- **The kernel adds no time that matters.** In one run it was 3 ms slower than calling the functions by hand, and in another it was 4 ms faster, so the difference is just noise. What it gives in return is one place where functions are registered with names and descriptions. A later step, such as an LLM planner or the Lab 3 API, can find and call them there.

## Screenshots

Terminal runs of `main.py`, one part at a time. The full console output of a complete run is in [outputs/run_log.txt](outputs/run_log.txt).

| File | Shows |
|---|---|
| [screenshots/01_single.png](screenshots/01_single.png) | `python main.py single`: the registered functions, and each function run on its own |
| [screenshots/02_chain.png](screenshots/02_chain.png) | `python main.py chain`: the four chain steps on the messy file and the full report with the processing log |
| [screenshots/02b_chain_report.png](screenshots/02b_chain_report.png) | the same chain on the second file (`students_small.csv`) |
| [screenshots/03_compare_errors.png](screenshots/03_compare_errors.png) | `python main.py compare errors`: manual calls versus the chain, and all eight error tests |

My reflection is in [reflection.md](reflection.md).

## Files

```text
main.py                     runs the four parts: single functions, chain, comparison, error tests
service_wrapper.py          StudentAnalysisService: the kernel, run_function and run_chain
plugins/student_plugin.py   the four native functions (@kernel_function)
requirements.txt            semantic-kernel, pandas
data/                       the raw file, a second file and two broken files
outputs/                    every step's output and the full run log
screenshots/                terminal screenshots
reflection.md               my learning reflection
```
