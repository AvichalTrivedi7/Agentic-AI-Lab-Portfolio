# Lab 6: CrewAI Role-Based Agents with Task Coordination

Avichal Trivedi, 24215206, B.Sc. Data Science and Artificial Intelligence (Hons.)

Scenario: Riya is a final-year student who wants a Data Analyst job. She knows Python basics, SQL basics and Excel. A crew of three CrewAI agents reads a Data Analyst job description and prepares a 2-week placement plan for her. I ran the same tasks with `Process.sequential` and with `Process.hierarchical` (a Placement Officer as manager), and watched both runs with callbacks, a log file and usage metrics.

## Model: Gemini instead of Ollama

The brief's setup uses Ollama with `llama3.2` on the laptop. I used the Gemini free tier (`gemini/gemini-3.5-flash-lite`) through CrewAI's own `LLM` class instead, for two reasons:
- it is the same free model and key as all my other labs;
- it saved installing Ollama and a 2 GB model.

Only one line differs from the brief:

```python
llm = LLM(model="gemini/gemini-3.5-flash-lite", api_key=os.getenv("GEMINI_API_KEY"), temperature=0.3)
# brief: llm = LLM(model="ollama/llama3.2", base_url="http://localhost:11434")
```

CrewAI needs Python 3.10 to 3.13. My main environment is 3.14, so this lab has its own 3.13 virtual environment.

## How to run

```bash
py -3.13 -m venv .venv313
.venv313\Scripts\activate
pip install -r Lab6/requirements.txt
cd Lab6
python lab6_crew.py sequential
python lab6_crew.py hierarchical
```

The key is read from `GEMINI_API_KEY` in the `.env` file in the repository root. Each run writes to `outputs/<process>/`:
- `riya_plan.md`, the final plan (the task's `output_file`);
- `crew_log.txt` (`output_log_file`);
- `callbacks.txt`, the `task_callback` lines;
- `metrics.json`, the time taken and `crew.usage_metrics`;
- `console.txt`, the full verbose output.

## Design (Tasks 1 and 2)

| Agent | Role | Goal | Task | Context received |
|---|---|---|---|---|
| analyst | Job Market Analyst | find the 5 most important skills in a job post | extract 5 skills from `{job_post}`, numbered, with why each matters | none (reads the job post) |
| advisor | Skill Gap Advisor | compare the skills with the profile and rank the gaps | table Skill, Knows now, Gap, Priority for `{profile}`, plus the biggest risk | the Job Market Analyst's 5 skills (`context=[skills]`) |
| coach | Study Plan Coach | turn the gaps into a day-wise 2-week plan | Day 1 to Day 14, each with a topic, a free resource and a small task, then a mock-interview checklist; `output_file=riya_plan.md` | the Skill Gap Advisor's table (`context=[gaps]`) |
| placement_officer | Placement Officer (manager, hierarchical run only) | get a complete plan by assigning work and checking it | none of its own: it delegates the three tasks | everything |

- Every worker agent has a role, goal, backstory and the same `llm`, with `allow_delegation=False` and `verbose=True`.
- The manager needs `allow_delegation=True`, because delegating is its whole job.
- In the hierarchical run the three tasks are created without an agent, so the manager has to decide who does each one.
- The job post and Riya's profile are passed with `crew.kickoff(inputs={"job_post": ..., "profile": ...})` into the `{job_post}` and `{profile}` placeholders.
- The job post is one I wrote, based on typical fresher Data Analyst posts.

## Runs (Tasks 3, 4 and 5)

Both runs are real, on 2026-12-12, and every screenshot shows my username and the time in its first line.

| | Sequential | Hierarchical |
|---|---|---|
| Who did each task | analyst, then advisor, then coach, in the order I listed | the Placement Officer called `delegate_work_to_coworker` three times: Job Market Analyst, then Skill Gap Advisor, then Study Plan Coach |
| Time (wall clock) | 10.0 s | 19.6 s |
| Model requests (`successful_requests`) | 9 | 36 |
| Total tokens (`usage_metrics`) | 10,974 | 60,620 |
| `task_callback` output | "TASK DONE by 'Job Market Analyst'", then Skill Gap Advisor, then Study Plan Coach | "TASK DONE by 'Placement Officer'" for all three |
| Plan | 14 days, checklist | 14 days, checklist |

The token numbers are approximate. CrewAI printed a warning that it has no native token count for this Gemini model, so it assumes one token per four characters.

### Where I saw delegation

In `outputs/hierarchical/console.txt` the manager starts every task itself ("Agent: Placement Officer"), then calls the tool `delegate_work_to_coworker` with arguments naming the coworker and a rewritten task. For example, `{'coworker': 'Skill Gap Advisor', 'task': "Compare the 5 required skills with Riya's profile and list the gaps in a table..."}`. For the study plan it passed the whole prioritised gap list in the `context` argument. The coworker's answer comes back as a tool result. The manager then gives its own "Final Answer", which in all three tasks was the coworker's work accepted without changes. So I saw assignment, but no work was sent back for changes in this run. Because the manager gives the final answer, the `task_callback` names the Placement Officer for every task.

### Observability features used

1. `output_log_file` on the Crew: `crew_log.txt` has a timestamped line for every task start and finish, with the agent and the output.
2. `task_callback`: prints which agent finished which task (`callbacks.txt`).
3. `step_callback`: added too, but it never fired in either run, so it printed nothing. I did not find out why. Each agent answered in a single step without tools, which may be the reason.
4. `crew.usage_metrics` printed after `kickoff`, saved in `metrics.json`.

## Comparison: sequential vs hierarchical

Both processes produced a complete 14-day plan with a free resource and a small task every day and a mock-interview checklist. Sequential took 10.0 s and about 11,000 tokens. Hierarchical took 19.6 s and about 60,600 tokens, because the manager reads every task, writes a delegation request, receives the full answer as a tool result and then repeats it as its own final answer. Every piece of work passes through the model twice. The two plans differ in focus. The sequential plan follows the job post more closely: it spends a day on window functions and one on DAX measures. The hierarchical plan covers all five skills, including communication, and ends with a two-day mini project, which I think suits a student better. But it dropped window functions, which the job post asks for. I saw delegation only in the hierarchical run, where the Placement Officer called `delegate_work_to_coworker` once per task and accepted each answer without asking for changes. For a fixed pipeline like this one, where I already know the order, sequential gave an equally good plan for a sixth of the cost. Hierarchical makes sense when the order or the right agent is not known in advance.

## Screenshots

| File | Shows |
|---|---|
| `screenshots/01_sequential_verbose.png` | verbose output of the sequential run (first two agents) |
| `screenshots/02_sequential_end_metrics_callbacks.png` | end of the sequential run, time, usage metrics, callbacks |
| `screenshots/03_hierarchical_delegation.png` | the manager delegating to each coworker |
| `screenshots/04_hierarchical_end_metrics_callbacks.png` | end of the hierarchical run, time, usage metrics, callbacks |
| `screenshots/05_crew_log.png` | the first lines of `crew_log.txt` |
| `screenshots/06_riya_plan_sequential.png`, `06_riya_plan_hierarchical.png` | the two final plans |

The screenshots are renderings of the saved console output and plan files, not photos of the terminal window. The plans were written by the model, and I have not checked every resource link in them.

## What failed, how I fixed it, what I would try next

The first problem was the setup: CrewAI does not install on Python 3.14, so I made a separate 3.13 environment. The `step_callback` never fired, so my step-level monitoring printed nothing. I kept the `task_callback`, log file and usage metrics, which did work. At the end of the sequential run CrewAI asked "View trace? [y/N]" (its tracing feature). It did not block, because the output went to a file, but a run that waits for a keyboard answer is a problem for automation. So I turned tracing off with `CREWAI_TRACING_ENABLED=false` for the hierarchical run. The token counts are estimates, because CrewAI has no native counter for this Gemini model. In the hierarchical run the manager accepted every answer as it was, so "review" did not really happen. Next I would give the manager an explicit check (for example, "every skill in the job post appears in the plan"). That would have caught the missing window functions. I would also try the brief's Ollama model to compare a small local model as manager.
