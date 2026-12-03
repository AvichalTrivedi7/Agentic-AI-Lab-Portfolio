# LCA 2: Student Performance Agent (function calling and Semantic Kernel)

## Objective

Build an AI agent that understands a question in plain English, chooses the right Python function, runs it, and answers from the real result, using a free OpenAI-compatible API. Then extend it with Semantic Kernel.

## The agent

**Problem.** Students often want quick answers about their marks: "what is my average?", "which subject should I work on?". A normal chatbot can do the maths itself, but it can get the numbers wrong, and nothing shows whether it did. In my agent the model never calculates: it picks a function, my Python code does the maths, and the model only explains the result.

**Example.** "My marks in Python, Statistics and Machine Learning are 85, 65 and 90. Calculate my average and identify my weakest subject." The agent calls `calculate_mean` and `identify_weakest_subject`, gets 80.0 and Statistics (65), and adds a short interpretation.

| Native function | What it does |
|---|---|
| `calculate_mean(marks)` | average of the marks |
| `identify_weakest_subject(subjects, marks)` | the subject with the lowest marks |
| `calculate_percentage(marks, max_marks=100)` | total as a percentage of the maximum |

All three check their input first (non-empty list, numbers only, 0 to `max_marks`) and raise a `ValueError` with a clear message otherwise.

## Architecture

![Architecture](architecture.png)

| Requirement | Where in the notebook |
|---|---|
| Free API connection and test | section 1 |
| Three native Python functions with validation | section 2 |
| JSON schema for each function | section 3 (`TOOLS`) |
| Model selects the function, my code runs it, final answer from the result | section 4 (`run_agent`, `run_tool`) |
| Exception handling | sections 1, 2 and 5 |
| Semantic Kernel: kernel, plugin, `kernel.invoke()`, semantic function, final report | section 6 |
| The five test scenarios | section 7 |

**About the API.** The activity suggests Groq. I used the Gemini free tier (`gemini-3.5-flash-lite`) with the same key as my Labs 1 and 2. Both have an OpenAI-compatible endpoint, so the code uses the normal `openai` library either way; only `BASE_URL`, `MODEL` and the key change.

## How to run

**On Google Colab**
1. Open `lca2_student_performance_agent.ipynb` in Colab.
2. Click the key icon in the left sidebar, add a secret named `GEMINI_API_KEY` (free at [aistudio.google.com](https://aistudio.google.com)), and allow notebook access.
3. Runtime > Run all. The first cell installs `openai`, `python-dotenv` and `semantic-kernel`.

**On a laptop:** follow the setup in the main README (key in `.env`), then open the notebook and run all cells.

## Results

All outputs come from the executed notebook (run on 3 December 2026, 0 errors). The test results are also saved in [outputs/test_results.json](outputs/test_results.json).

**Sample interaction (section 4).** The model called `calculate_mean([85, 65, 90])` and got 80.0, then `identify_weakest_subject(...)` and got Statistics, 65. Its answer: "Your average marks are 80.0, and your weakest subject is Statistics with 65 marks", followed by a suggestion to practise statistics every week.

**Semantic Kernel (section 6).** The three native functions ran through `kernel.invoke()` with no API call (average 80.0, percentage 80.0, weakest Statistics). The semantic function turned these numbers into a short report that names Statistics and gives two study suggestions. The final report prints the marks table, the three numbers and that interpretation.

### Activity 5: testing the agent

| Scenario | Question | Functions called (real results) | Agent's answer |
|---|---|---|---|
| Single function | "My marks are 72, 88 and 64. What is my average?" | `calculate_mean` -> 74.67 | "Your average mark is 74.67", plus one suggestion |
| Multiple functions | 78 in DBMS, 54 in Statistics, 91 in Python: average, percentage and weakest subject | `calculate_mean` -> 74.33, `calculate_percentage` -> 74.33, `identify_weakest_subject` -> Statistics, 54 | all three results, and that Statistics is pulling the average down |
| Invalid numerical input | marks 85, 120 and -5 | `calculate_percentage` -> error: "120 is outside the valid range 0 to 100" | explained that 120 is invalid and asked for marks between 0 and 100 |
| Missing information | "Find my weakest subject." | `identify_weakest_subject({})` -> error: missing `subjects` and `marks` | asked for the subjects and their marks |
| Outside the agent's functionality | "What will the weather be in Delhi tomorrow?" | none | said it only helps with marks, averages, percentages and weakest subjects |

**Areas for improvement I found.**
- **Missing information:** my system prompt says to ask when information is missing, but the model still called the function with no arguments. It only asked after my code returned the error. The validation inside the functions is what made this safe, so I would not rely on the prompt alone.
- **Invalid input:** the error named only 120. The validation stops at the first bad value, so the student is not told that -5 is also wrong. It should collect all invalid values.
- **Single function:** the student gave no subject names, but the answer still told them to "focus your study time more evenly across all subjects", which is generic advice not based on the data.
- With the default maximum of 100, the percentage always equals the average, so `calculate_percentage` is only useful when `max_marks` is different (for example out of 50).

## Activity 6: critical thinking and reflection

**How does your AI agent differ from a conventional chatbot?**
A chatbot only produces text from what it learned. My agent can act: the model decides which function it needs, my code runs it, and the answer is built from the real result. The numbers are calculated by Python, so they are exact and can be checked, and the agent can call several functions one after another for one question.

**How does the LLM identify the appropriate function?**
It reads the JSON schemas I send with every request: each function's name, description and parameters. It matches the question against the descriptions and fills in the arguments from the question. That is why the descriptions have to be clear. In the multiple function test it picked all three functions from one sentence.

**Does the LLM execute Python functions directly?**
No. It only returns a tool call: the function name and the arguments as JSON. My `run_tool` function looks up the real Python function, runs it, and sends the result back as a `tool` message. The model never sees or runs my code.

**What happens when an incorrect function is selected?**
If the name does not exist, `run_tool` returns "unknown function" instead of crashing (tested in section 5). If an existing function gets wrong or missing arguments, the error is sent back to the model as the tool result, and the model can correct itself or ask the student. This happened in the missing information test. If the model picked a valid but wrong function, my code could not tell, and the answer would be wrong; only better descriptions or a check by the controller would catch that.

**How does Semantic Kernel improve code reusability?**
The functions are registered once as a plugin and the kernel can call them anywhere with `kernel.invoke()`, in code, from a prompt, or later by an agent. My plugin methods reuse the same functions from section 2, so the maths and validation exist only once. The AI service is also registered once in the kernel and shared by all semantic functions.

**What is the difference between native and semantic functions?**
A native function is ordinary Python code: it gives the same exact result every time and needs no API (`calculate_mean`). A semantic function is a prompt template with placeholders like `{{$average}}`: the LLM writes the result, so it can interpret and explain, but the wording changes from run to run. I used native functions for the numbers and a semantic function for the interpretation.

**How can your agent be made more reliable?**
Collect all validation errors instead of stopping at the first. Check in my own code that the arguments are complete before calling a function, instead of trusting the model to ask. Set the temperature low for the tool-selection step. Test more questions per scenario, because one run of each is not enough to show the model always behaves the same way.

**What limitations did you observe while using the free API?**
Free tiers allow only a few requests per minute, so the tests wait 5 seconds between questions (in my Lab 2 the free tier returned 429 and 503 errors, which my retry code handled). Gemini's OpenAI-compatible endpoint is not fully the same as OpenAI's: function calling broke until I sent the model's message back exactly as it came, because Gemini adds a hidden "thought signature" to each tool call. Free models also change: when I checked Groq for this activity, its two Llama models had already been shut down.

## Reflection

The hardest part was not the functions but the loop around them. My first version rebuilt the model's tool request as a plain dictionary, and Gemini rejected the next request because the hidden thought signature was missing. Sending the message back unchanged fixed it. Semantic Kernel also failed at first, because its prompt templates do not accept a Python list, so I pass every value as text. The tests showed that the system prompt is not enough on its own: the model called a function with no arguments even though the prompt said to ask. My input validation caught it, and that is the main lesson for me: the agent is reliable because of the checks in my code, not because the model always follows instructions. Next I would report all invalid marks at once and add a check that asks for missing data before any function runs.

## Screenshots

Taken from a run of the notebook on Google Colab, so the wording of the model's answers can differ slightly from the saved outputs. One difference: in the Colab run, the missing information test asked for the subjects and marks straight away, without calling a function first.

| File | Shows |
|---|---|
| [screenshots/01_sample_interaction.png](screenshots/01_sample_interaction.png) | the system prompt and the start of the agent loop (section 4) |
| [screenshots/01b_sample_interaction.png](screenshots/01b_sample_interaction.png) | the sample interaction with the tool calls and the answer (section 4) |
| [screenshots/02_semantic_kernel_report.png](screenshots/02_semantic_kernel_report.png) | the Semantic Kernel plugin with the three native functions (section 6) |
| [screenshots/02b_semantic_kernel_report.png](screenshots/02b_semantic_kernel_report.png) | the native functions run with `kernel.invoke()` (section 6) |
| [screenshots/02c_semantic_kernel_report.png](screenshots/02c_semantic_kernel_report.png) | the final report with the semantic function's interpretation (section 6) |
| [screenshots/03_test_scenarios.png](screenshots/03_test_scenarios.png) | the five test cases in code (section 7) |
| [screenshots/03b_test_scenarios.png](screenshots/03b_test_scenarios.png) | the results of all five test scenarios (section 7) |

## Files

```text
lca2_student_performance_agent.ipynb   the agent: functions, schemas, agent loop, Semantic Kernel, tests
architecture.png                       architecture diagram
outputs/test_results.json              the five test scenarios with tool calls and answers
screenshots/                           output screenshots from Colab
```
