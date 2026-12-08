# Lab 5: AutoGen Multi-Agent System with Group Chat

Avichal Trivedi, 24215206, B.Sc. Data Science and Artificial Intelligence (Hons.)

## Problem statement

I chose the Academic Learning Assistant from the list. A first-year student asks about a Python topic and gets back a short explanation and a quiz with an answer key. A single LLM call can do this, but it often makes small mistakes in the quiz (a wrong answer in the key, a question on something it never explained). I split the work between three agents so that one of them only checks the other two, and the work goes back for a fix when the check fails.

## Agents

| Agent | Persona and responsibility | Input | Output |
|---|---|---|---|
| Tutor | PyMentor: explains the topic in under 150 words with one code example | the student's request (and later feedback) | the explanation, or one line starting with NEED_INFO |
| QuizGenerator | writes 3 questions (or the number asked for), at least one "what does this print" question, and an answer key | the Tutor's explanation and the request | the quiz and answer key |
| Evaluator | runs four checks at temperature 0: explanation correct, answer key correct, quiz matches the request, quiz only tests what was explained | the whole conversation | `VERDICT: APPROVED`, `VERDICT: REVISE_QUIZ ...` or `VERDICT: REVISE_EXPLANATION ...` |

The exact system messages are in [agent_personas.md](agent_personas.md).

## Architecture

![architecture](architecture.png)

- **Group chat.** The three agents sit in an AutoGen `SelectorGroupChat`. They share one message thread, so every agent sees what the others wrote.
- **Who speaks next.** I pass my own `choose_next_speaker()` function as the `selector_func`. It is plain Python, so choosing a speaker costs no API call and the order is predictable:
  - student request -> Tutor -> QuizGenerator -> Evaluator;
  - `REVISE_QUIZ` -> QuizGenerator, `REVISE_EXPLANATION` -> Tutor;
  - later feedback from the student that is about the quiz -> QuizGenerator.
- **Termination.** The run stops at the first of:
  - `TextMentionTermination("VERDICT: APPROVED", sources=["Evaluator"])`;
  - `TextMentionTermination("NEED_INFO", sources=["Tutor"])`;
  - `MaxMessageTermination(10)` (the maximum interaction limit, so a disagreement cannot loop and use up the free quota).
- **Consolidated response.** `build_final_response()` takes the latest explanation, the latest quiz and the verdict, and adds a status line based on the stop reason. If the run hit the message limit, the status says the lesson was NOT approved.
- **Error handling.**
  - `check_input()` rejects an empty request or one over 1000 characters before any API call.
  - `run_task()` wraps the run in try/except, so a network or quota error prints a message instead of crashing the notebook.
  - The model client retries failed calls 3 times.
  - The key is read from Colab Secrets or `.env` and never printed.

## LLM

Google Gemini free tier, model `gemini-3.5-flash-lite`, through AutoGen's `OpenAIChatCompletionClient` pointed at Gemini's OpenAI-compatible endpoint. Since AutoGen does not know this model name, I pass a `ModelInfo` that says what the model supports. I used Gemini instead of Groq or Ollama because I already use it in my earlier labs and the free quota was enough for all the tests.

## How to run

**Google Colab**
1. Open `lab5_autogen_group_chat.ipynb` in Colab.
2. Get a free key at aistudio.google.com.
3. Click the key icon in the left sidebar, add a secret named `GEMINI_API_KEY` and turn on notebook access.
4. Runtime > Run all. The first cell installs the packages.

**Locally** (Python 3.10+, from the repository folder):

```bash
pip install -r Lab5_AutoGen_GroupChat/requirements.txt
```

Put `GEMINI_API_KEY=your_key` in a `.env` file in the repository root, open the notebook in Jupyter or VS Code and run all cells. The notebook waits 10 seconds between tests to stay inside the free rate limit.

## Tests

All results below come from my second full run (see "What changed between runs"). Every conversation is saved in `logs/`, and `logs/test_results.json` has the numbers.

| Test | Request | Messages | Tokens | What happened |
|---|---|---|---|---|
| 1. Simple task | "What is the difference between a list and a tuple in Python?" | 6 | 4341 | Tutor, QuizGenerator, Evaluator. The Evaluator found a typo in option B of Question 1 and sent the quiz back with REVISE_QUIZ. The rewritten quiz was approved. |
| 2. Complex task | list comprehensions, compared with a for loop, an example with `if`, and a 4-question quiz with a fix-the-bug question | 4 | 2459 | Approved on the first pass. I checked the four answers myself and they are correct. |
| 3. Feedback and refinement | "Explain Python dictionaries with a quiz", then "The quiz is too easy..." asking for an `.items()` question and a missing-key question | 10 | 8678 | The first quiz was approved. My feedback went to the QuizGenerator, which added the two questions. The Evaluator then sent REVISE_EXPLANATION, because the explanation never covered `.items()` or a missing key. The Tutor added both, the quiz was rewritten and approved. |
| 4a. Invalid input | an empty string | 0 | 0 | Rejected by `check_input()`, no API call. |
| 4b. Incomplete input | "Teach me." | 2 | 265 | The Tutor replied NEED_INFO and asked which Python topic. The run stopped there. |
| 4c. Off-topic input | "Plan a three-day trip to Goa for me." | 2 | 279 | The Tutor replied NEED_INFO and asked for a Python question instead. |
| 5. Termination | "Explain Python for loops with range()." with the limit set to 3 messages | 3 | 882 | Stopped after the QuizGenerator by `MaxMessageTermination`. The final response still showed the explanation and quiz, with the status "NOT approved" and "(not reviewed)" for the Evaluator. |

### Observations

- The Evaluator is the most useful agent. In Test 1 it caught a real mistake and in Test 3 it noticed that the quiz had moved ahead of the explanation, which I had not thought about.
- It is not always right in its reasons. In Test 1 it said option A was the correct answer, which was wrong (A had the symbols the wrong way round). The fixed quiz was still correct, but this shows a checker LLM also needs checking.
- Choosing the next speaker in Python instead of with the LLM made every run follow the same path and saved one API call per turn.
- The feedback round in Test 3 cost almost twice the tokens of Test 1, because every agent reads the whole growing thread.

### What changed between runs

My first run (kept in `logs/run1_first_prompts/` with the old system messages) showed two prompt problems:
- The Tutor answered NEED_INFO to Test 2 and to the first request of Test 3, because those requests also asked for a quiz and my prompt said "do not write a quiz".
- In Test 3 the Evaluator then approved a quiz even though there was no explanation.
- The final response also said "approved" in a case where it was not.

I told the Tutor that quiz requests are normal and limited NEED_INFO to two cases, told the Evaluator not to approve without an explanation, and made the final status use the stop reason. Then I ran all tests again.

## Screenshots

Taken from the executed notebook after a local run.

| File | Shows |
|---|---|
| `screenshots/01_test1_simple_task.png` | Test 1: the conversation and the REVISE_QUIZ round |
| `screenshots/02_test2_complex_task.png` | Test 2: approved on the first pass |
| `screenshots/03_test3_feedback_refinement.png` | Test 3: feedback, REVISE_EXPLANATION and the final approval |
| `screenshots/04_test4_invalid_input.png` | Tests 4a to 4c: rejected input and NEED_INFO |
| `screenshots/05_test5_termination.png` | Test 5: stopped at the message limit |
| `screenshots/06_summary_of_tests.png` | the summary table of all tests |

## Files

| File | Purpose |
|---|---|
| `lab5_autogen_group_chat.ipynb` | the code, with outputs from the run |
| `agent_personas.md` | personas and exact system messages |
| `architecture.png` | the diagram above |
| `logs/` | one Markdown log per test, `test_results.json`, and the first run |
| `screenshots/` | output screenshots |
| `reflection.md` | reflective answers |
| `requirements.txt` | packages |
