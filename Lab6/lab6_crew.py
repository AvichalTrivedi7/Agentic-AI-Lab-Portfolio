"""Lab 6: a CrewAI placement preparation crew for Riya.

Three role-based agents read a Data Analyst job description and prepare a 2-week study plan.
The same tasks run twice: once with Process.sequential and once with Process.hierarchical,
where a Placement Officer manager decides who does each task and reviews the work.

Run (Python 3.10 to 3.13, from the Lab6 folder):
    python lab6_crew.py sequential
    python lab6_crew.py hierarchical
"""
import datetime
import getpass
import json
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from crewai import LLM, Agent, Crew, Process, Task

HERE = Path(__file__).resolve().parent
MODEL = "gemini/gemini-3.5-flash-lite"   # Gemini free tier (the brief's Ollama setup was replaced, see README)

load_dotenv(HERE.parent / ".env")
if not os.getenv("GEMINI_API_KEY"):
    raise SystemExit("GEMINI_API_KEY not found. Put GEMINI_API_KEY=your_key in a .env file.")
llm = LLM(model=MODEL, api_key=os.getenv("GEMINI_API_KEY"), temperature=0.3)

# ------------------------------------------------------------------ inputs
JOB_POST = """Data Analyst (Fresher), Bengaluru.
We are looking for a Data Analyst to join our business insights team.
Responsibilities: write SQL queries to pull and join data from our sales database; clean and analyse data
in Python (pandas); build dashboards in Power BI or Tableau; run basic statistical analysis (averages,
trends, A/B test results); present findings to managers in clear reports.
Requirements: strong SQL (joins, group by, window functions), Python with pandas, Excel (pivot tables,
VLOOKUP/XLOOKUP), one BI tool (Power BI or Tableau), basic statistics, good communication."""

PROFILE = """Riya, final-year B.Sc. student. Wants a Data Analyst job.
Knows: Python basics (variables, loops, functions, lists), SQL basics (SELECT, WHERE, ORDER BY),
Excel (formulas, sorting, simple charts). Has not used pandas, Power BI or Tableau.
Can study about 3 hours a day."""

# ------------------------------------------------------------------ Task 1: agents
analyst = Agent(
    role="Job Market Analyst",
    goal="Find the 5 most important skills an employer asks for in a job description",
    backstory="You have read thousands of Indian job posts for data roles and can tell which skills "
              "decide the hiring and which are only nice to have.",
    llm=llm, allow_delegation=False, verbose=True)

advisor = Agent(
    role="Skill Gap Advisor",
    goal="Compare the required skills with the student's profile and list the gaps by priority",
    backstory="You are a placement mentor who has helped many final-year students. You are honest about "
              "what a student does not know yet and you rank gaps by how much they matter for the job.",
    llm=llm, allow_delegation=False, verbose=True)

coach = Agent(
    role="Study Plan Coach",
    goal="Turn the skill gaps into a realistic day-wise 2-week study plan",
    backstory="You design short, practical study plans with free resources and a small task every day, "
              "so a student can see progress in two weeks.",
    llm=llm, allow_delegation=False, verbose=True)

# Task 4: the manager for the hierarchical run. A manager must be allowed to delegate.
placement_officer = Agent(
    role="Placement Officer",
    goal="Get a complete, correct 2-week placement plan for the student by giving each job to the right "
         "team member and checking their work",
    backstory="You run the university placement cell. You do not do the analysis yourself: you assign it "
              "to your Job Market Analyst, Skill Gap Advisor and Study Plan Coach, and you send work back "
              "if it is incomplete.",
    llm=llm, allow_delegation=True, verbose=True)


# ------------------------------------------------------------------ Task 2: tasks with context chaining
def make_tasks(out_dir, assign_agents):
    """Build the three tasks. In the hierarchical run the manager assigns them, so agents are left empty."""
    skills = Task(
        description="Read this job description and extract the 5 most important skills for the job.\n\n"
                    "Job description:\n{job_post}",
        expected_output="A numbered list of exactly 5 skills, most important first, each with one line "
                        "saying why the employer needs it.",
        agent=analyst if assign_agents else None)
    gaps = Task(
        description="Compare the 5 required skills (given to you as context) with this student's profile. "
                    "List the gaps, highest priority first.\n\nStudent profile:\n{profile}",
        expected_output="A table with columns: Skill | What the student knows now | Gap | Priority (High, "
                        "Medium, Low), followed by one line on the biggest risk.",
        agent=advisor if assign_agents else None,
        context=[skills])          # receives the Job Market Analyst's output
    plan = Task(
        description="Using the prioritised skill gaps (given to you as context), prepare a day-wise 2-week "
                    "study plan for the student. The student can study about 3 hours a day.",
        expected_output="A Markdown plan with Day 1 to Day 14. For each day: topic, what to do (with one free "
                        "resource), and a small task to prove progress. High-priority gaps come first. "
                        "End with a short mock-interview checklist.",
        agent=coach if assign_agents else None,
        context=[gaps],            # receives the Skill Gap Advisor's output
        output_file=str(out_dir / "riya_plan.md"))
    return [skills, gaps, plan]


# ------------------------------------------------------------------ Task 5: observability
CALLBACK_LINES = []


def note(text):
    line = f"[{datetime.datetime.now():%H:%M:%S}] {text}"
    print(line)
    CALLBACK_LINES.append(line)


def step_callback(step):
    """Called after every step (thought, tool use or final answer) of any agent."""
    kind = type(step).__name__
    text = str(getattr(step, "output", None) or getattr(step, "text", "") or "").replace("\n", " ")
    note(f"STEP {kind}: {text[:90]}")


def task_callback(output):
    """Called when a task finishes: shows which agent finished which task."""
    note(f"TASK DONE by '{output.agent}': {output.description.splitlines()[0][:70]}")


def run(mode):
    out_dir = HERE / "outputs" / mode
    out_dir.mkdir(parents=True, exist_ok=True)
    hierarchical = mode == "hierarchical"
    crew = Crew(
        agents=[analyst, advisor, coach],
        tasks=make_tasks(out_dir, assign_agents=not hierarchical),
        process=Process.hierarchical if hierarchical else Process.sequential,
        manager_agent=placement_officer if hierarchical else None,
        verbose=True,
        max_rpm=10,                                   # stay inside the free-tier rate limit
        output_log_file=str(out_dir / "crew_log.txt"),
        step_callback=step_callback,
        task_callback=task_callback)

    print(f"Lab 6 {mode} run by {getpass.getuser()} on {datetime.datetime.now():%Y-%m-%d %H:%M:%S}, model {MODEL}")
    start = time.time()
    result = crew.kickoff(inputs={"job_post": JOB_POST, "profile": PROFILE})
    seconds = round(time.time() - start, 1)

    metrics = crew.usage_metrics.model_dump() if crew.usage_metrics else {}
    print(f"\nTime taken: {seconds} s")
    print(f"Usage metrics: {metrics}")
    (out_dir / "callbacks.txt").write_text("\n".join(CALLBACK_LINES), encoding="utf-8")
    (out_dir / "metrics.json").write_text(json.dumps({"mode": mode, "seconds": seconds, "usage_metrics": metrics},
                                                     indent=2), encoding="utf-8")
    (out_dir / "final_output.md").write_text(str(result), encoding="utf-8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    mode = sys.argv[1] if len(sys.argv) > 1 else "sequential"
    if mode not in ("sequential", "hierarchical"):
        raise SystemExit("Use: python lab6_crew.py sequential | hierarchical")
    run(mode)
