# Lab 10: Systematic Prompt Engineering with Evaluation Rubrics

Avichal Trivedi, 24215206, B.Sc. Data Science and Artificial Intelligence (Hons.)

CampusBot has to write a 5-question multiple-choice quiz on a syllabus topic for 6th-semester students. Every question needs 4 options, exactly one correct answer, a one-line explanation and a difficulty level, and the whole quiz must come back as JSON. I wrote five prompt versions, each adding one technique, and measured each one in three ways: automatic Python checks, an LLM-as-judge with my rubric, and my own rubric scores.

## How to run

```bash
pip install -r Lab10/requirements.txt
cd Lab10
python lab10_prompts.py run      # 75 generations -> results.csv (resumes if stopped)
python lab10_prompts.py check    # automatic checks, pass rate per version
python lab10_prompts.py judge    # LLM-as-judge on 25 outputs -> judge_scores.csv
python lab10_prompts.py sheet    # human_scoring_sheet.md and an empty human_scores.csv
python lab10_prompts.py report   # results_table.md and scores_by_version.png
```

LLM: Gemini free tier `gemini-3.5-flash-lite` through the `openai` library (Gemini's OpenAI-compatible endpoint), temperature 0.7 for the quizzes and 0 for the judge, with `time.sleep(10)` between calls. The key comes from `GEMINI_API_KEY` in `.env`, which git ignores through the repository's ignore rules.

## Task 1: test set and rubric

**Five topics from the syllabus:**
1. CrewAI processes (sequential and hierarchical)
2. behavior trees (sequences, selectors and decorators)
3. retrieval-augmented generation (RAG)
4. PEAS descriptions of agents
5. reactive versus deliberative agents

**Rubric (each criterion 1 to 5; 2 and 4 lie between the levels described):**

| Criterion | 1 | 3 | 5 |
|---|---|---|---|
| Correctness | two or more questions or answers are wrong | one question or answer is wrong or misleading | every question and answer is factually correct |
| Exactly one correct option, good distractors | several questions have more than one correct option or useless distractors | one question has a second defensible answer or an obviously silly distractor | every question has exactly one correct option and three believable wrong ones |
| Clarity | most questions are unclear | one or two questions are wordy or ambiguous | every question is short, unambiguous and readable for a 6th-semester student |
| Difficulty matches the label | no labels, or labels unrelated to the questions | labels missing for some, or one or two clearly wrong | every label fits and the set has a mix (about 2 easy, 2 medium, 1 hard) |
| Format | not JSON, or most fields missing | content all there but JSON wrapped in extra text, or one field missing or misnamed | valid JSON only, 5 questions, 4 options each, answer copied from the options, explanation and difficulty for each |

The same rubric text is given to the judge (`RUBRIC` in the code).

## Task 2: prompt versions and change log

| Version | File | What I added | Why |
|---|---|---|---|
| v1 | `prompts/v1.txt` | Baseline: "Create a 5-question multiple-choice quiz on {topic}." | to see what the model does with no guidance |
| v2 | `prompts/v2.txt` | Role and audience: a university examiner, 6th-semester B.Sc. Data Science and AI students, Agentic AI course | to set the level and tone of the questions |
| v3 | `prompts/v3.txt` | Constraints and the exact JSON schema: 5 questions, 4 options, one correct, believable distractors, one-line explanation, difficulty mix 2/2/1, "return ONLY valid JSON", `answer` = exact option text | the output must be machine-readable and complete |
| v4 | `prompts/v4.txt` | One complete few-shot example question in the required format (on agent memory, not one of the test topics) | to show the exact shape of a good question and a plausible set of distractors |
| v5 | `prompts/v5.txt` | A self-check step: work out each answer, make sure only one option is correct, the answer text matches an option, the explanation and difficulty fit, the JSON is valid, then output only the final JSON | to catch wrong answers and format slips before replying |

## Task 3: runs and automatic checks

Every version ran on every topic 3 times at temperature 0.7: 75 outputs, all saved in `results.csv` (version, topic, run, output, plus the check results). `auto_check()` in the code checks each output:
- valid JSON (a markdown code fence would be removed first and recorded; none of the 75 outputs had one);
- exactly 5 questions;
- 4 options each;
- the `answer` text appears exactly once among the options;
- all fields present (question, options, answer, explanation, difficulty).

An output passes only if every check passes.

| Version | Pass rate | Why outputs failed |
|---|---|---|
| v1 | 0/15 | never JSON: a Markdown quiz with A) B) C) D) |
| v2 | 0/15 | never JSON (longer Markdown, with difficulty labels) |
| v3 | 13/15 | CrewAI run 1: broken JSON (`},-{` between questions); RAG run 1: question 4 has no explanation |
| v4 | 13/15 | RAG run 3 and PEAS run 1: broken JSON (an extra comma, `},}`) |
| v5 | 13/15 | PEAS run 1: broken JSON (extra commas); CrewAI run 2: the answer "A manager agent to coordinate tasks" is not word for word the option "A manager LLM or manager agent to coordinate tasks" |

## Task 4: human scoring and LLM-as-judge

**Judge prompt** (`JUDGE_PROMPT` in the code). It gives the model:
- the topic;
- my full rubric;
- the quiz output exactly as returned.

It asks the judge to check every answer itself, and to return JSON with a score (1 to 5) and a short reason for each criterion. The judge runs at temperature 0 on run 1 of every version and topic (25 outputs). The results are in `judge_scores.csv`, with a reason for every score.

**Judge averages per criterion** (out of 5, mean of the 5 topics):

| Version | Correctness | One correct, good distractors | Clarity | Difficulty matches | Format |
|---|---|---|---|---|---|
| v1 | 4.6 | 4.6 | 5.0 | 1.0 | 1.0 |
| v2 | 5.0 | 5.0 | 5.0 | 3.0 | 1.0 |
| v3 | 4.6 | 4.6 | 5.0 | 4.6 | 4.6 |
| v4 | 5.0 | 5.0 | 5.0 | 4.8 | 4.6 |
| v5 | 5.0 | 5.0 | 5.0 | 5.0 | 4.6 |

**My own scores.** `python lab10_prompts.py sheet` wrote `human_scoring_sheet.md`, which shows the same 25 outputs in a readable form with the rubric, and an empty `human_scores.csv`. I score each output there myself. Then `python lab10_prompts.py report` fills the "Avg human score" column and counts the outputs where my score and the judge's differ by more than 1 point. Until I have scored them, the table says "pending". I did not want any other scores to stand in for mine.

**Where the judge was wrong.** Even before comparing with my scores, three of the judge's own reasons contradict the rubric. For v3 behavior trees, v3 reactive vs deliberative and v4 reactive vs deliberative, it gave "difficulty matches" a 4. Its reason was that the set had "2 easy, 2 medium, and 1 hard", which is exactly the mix the rubric asks for, so the score should be 5. It also gave v1 and v2 a 5 for clarity even though they ignored the requested format. That is correct by the rubric (format is scored separately), but it shows that the content scores alone hide a format failure.

## Task 5: results

| Version | Auto-check pass rate | Avg human score | Avg judge score | Consistency across 3 runs |
|---|---|---|---|---|
| v1 | 0/15 | pending | 3.24 | 5/5 topics gave the same check result in all 3 runs |
| v2 | 0/15 | pending | 3.80 | 5/5 |
| v3 | 13/15 | pending | 4.68 | 3/5 |
| v4 | 13/15 | pending | 4.88 | 3/5 |
| v5 | 13/15 | pending | 4.92 | 3/5 |

"Consistency" counts the topics where all 3 runs got the same automatic check result. v1 and v2 are "consistent" only because they always fail.

![scores](scores_by_version.png)

### Analysis

The biggest improvement came from v3, the exact constraints and JSON schema. The automatic pass rate jumped from 0/15 to 13/15, and the judge's format score from 1.0 to 4.6. Without a schema, v1 and v2 always returned a Markdown quiz that a program cannot read. The role and audience in v2 helped a little: the judge's difficulty score rose from 1.0 to 3.0 because v2 started labelling difficulty, and v2's answers were judged fully correct. But v2 still failed every check. The few-shot example (v4) and the self-check step (v5) gave little measurable gain. The pass rate stayed at 13/15, and the judge's average rose only from 4.68 to 4.88 and 4.92, mostly on difficulty labels.

Two typical failures remained in every structured version. First, broken JSON syntax: stray commas such as `},}` or `},-{` between questions, which happened even in v5 after it was told to check the JSON. Second, small mismatches: a missing explanation (v3) and an answer that was not copied word for word from its option (v5). These failures were random: the same prompt and topic passed in one run and failed in another.

I recommend v5. It had the highest judge score and the best difficulty labels, and its outputs were the shortest of the structured versions. But no prompt reached 15/15, so in CampusBot I would also run my automatic checks in code and ask the model again when an output fails. A prompt alone does not guarantee valid JSON.

## Files

| File | What it is |
|---|---|
| `lab10_prompts.py` | all the code: runs, checks, judge, scoring sheet, report |
| `prompts/v1.txt` to `v5.txt` | the five prompt versions |
| `results.csv` | the 75 outputs and their check results |
| `judge_scores.csv` | judge scores and reasons for the 25 outputs |
| `human_scoring_sheet.md`, `human_scores.csv` | my scoring sheet and my scores |
| `results_table.md`, `scores_by_version.png` | the results table and the chart |
| `run_log.txt` | what the run printed, including the retries |

## What failed, how I fixed it, what I would try next

The free tier dropped some calls with connection errors, a rate limit and a timeout. The run waited and retried each one, and saved after every output so that nothing was lost (`run_log.txt` shows the retries). I also learned not to trust the judge blindly: its reasons sometimes contradicted its own score, so I read every reason. The human scores still have to be filled in by me. Next I would add the automatic check plus one automatic retry inside the generator, use the model's JSON mode (`response_format`) to remove the syntax errors, and run the judge twice to see how consistent it is with itself.
