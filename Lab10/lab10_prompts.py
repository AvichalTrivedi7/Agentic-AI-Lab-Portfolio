"""Lab 10: systematic prompt engineering for a CampusBot MCQ quiz generator.

Five prompt versions (prompts/v1.txt to v5.txt) x 5 topics x 3 runs = 75 outputs, checked
automatically, scored by an LLM judge and by me (human_scores.csv), then compared.

Run (from the Lab10 folder), in this order:
    python lab10_prompts.py run      # 75 generations -> results.csv (skips rows already saved)
    python lab10_prompts.py check    # automatic checks -> added to results.csv, pass rates
    python lab10_prompts.py judge    # LLM-as-judge on run 1 of every version and topic -> judge_scores.csv
    python lab10_prompts.py sheet    # human scoring sheet (human_scoring_sheet.md + human_scores.csv)
    python lab10_prompts.py report   # results table, chart, human vs judge comparison
"""
import csv
import json
import os
import re
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI, RateLimitError, InternalServerError, APIConnectionError

HERE = Path(__file__).resolve().parent
MODEL = "gemini-3.5-flash-lite"
BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
VERSIONS = ["v1", "v2", "v3", "v4", "v5"]
TOPICS = [
    "CrewAI processes (sequential and hierarchical)",
    "behavior trees (sequences, selectors and decorators)",
    "retrieval-augmented generation (RAG)",
    "PEAS descriptions of agents",
    "reactive versus deliberative agents",
]
RUNS = 3
CRITERIA = ["correctness", "one_correct_good_distractors", "clarity", "difficulty_match", "format"]
RESULTS = HERE / "results.csv"
JUDGE = HERE / "judge_scores.csv"
HUMAN = HERE / "human_scores.csv"


def client():
    load_dotenv(HERE.parent / ".env")
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise SystemExit("GEMINI_API_KEY not found. Put GEMINI_API_KEY=your_key in a .env file.")
    return OpenAI(api_key=key, base_url=BASE_URL, max_retries=0)


def complete(cl, prompt, temperature, retries=5):
    for attempt in range(1, retries + 1):
        try:
            r = cl.chat.completions.create(model=MODEL, temperature=temperature, timeout=90,
                                           messages=[{"role": "user", "content": prompt}])
            return r.choices[0].message.content or ""
        except (RateLimitError, InternalServerError, APIConnectionError) as e:
            if attempt == retries:
                raise
            print(f"  [retry] {type(e).__name__}, waiting {20 * attempt} s")
            time.sleep(20 * attempt)


def read_csv(path):
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


# ------------------------------------------------------------------ Task 3: run all versions
def run():
    cl = client()
    rows = read_csv(RESULTS)
    done = {(r["version"], r["topic"], r["run"]) for r in rows}
    for v in VERSIONS:
        template = (HERE / "prompts" / f"{v}.txt").read_text(encoding="utf-8")
        for topic in TOPICS:
            for n in range(1, RUNS + 1):
                if (v, topic, str(n)) in done:
                    continue
                # .replace, not .format: the prompts contain JSON braces
                output = complete(cl, template.replace("{topic}", topic), temperature=0.7)
                rows.append({"version": v, "topic": topic, "run": str(n), "output": output})
                write_csv(RESULTS, rows)        # save after every call so a crash loses nothing
                print(f"{v} | {topic[:40]:40} | run {n} | {len(output)} chars")
                time.sleep(10)                  # free-tier rate limit


# ------------------------------------------------------------------ automatic checks
def parse(output):
    """Return (data, fenced). Code fences (```json) are removed before parsing; 'fenced' records that they were there."""
    text = output.strip()
    fenced = text.startswith("```")
    if fenced:
        text = re.sub(r"^```[a-zA-Z]*\s*|\s*```$", "", text)
    try:
        return json.loads(text), fenced
    except json.JSONDecodeError:
        return None, fenced


def auto_check(output):
    data, fenced = parse(output)
    c = {"valid_json": data is not None, "no_code_fences": not fenced, "five_questions": False,
         "four_options_each": False, "answer_matches_one_option": False, "all_fields_present": False}
    qs = data.get("questions") if isinstance(data, dict) else None
    if isinstance(qs, list):
        c["five_questions"] = len(qs) == 5
        ok_q = [isinstance(q, dict) for q in qs]
        c["four_options_each"] = all(ok_q) and all(isinstance(q.get("options"), list) and len(q["options"]) == 4
                                                   for q in qs)
        c["answer_matches_one_option"] = all(ok_q) and all(
            isinstance(q.get("options"), list) and q["options"].count(q.get("answer")) == 1
            and len(set(map(str, q["options"]))) == len(q["options"]) for q in qs)
        c["all_fields_present"] = all(ok_q) and all(
            all(q.get(k) not in (None, "") for k in ("question", "options", "answer", "explanation", "difficulty"))
            for q in qs)
    # A pass needs every check except the fences one, which I only record.
    c["pass"] = all(v for k, v in c.items() if k != "no_code_fences")
    return c


def check():
    rows = read_csv(RESULTS)
    for r in rows:
        r.update({k: str(v) for k, v in auto_check(r["output"]).items()})
    write_csv(RESULTS, rows)
    print("Automatic check pass rate per version (all 15 outputs):")
    for v in VERSIONS:
        vr = [r for r in rows if r["version"] == v]
        print(f"  {v}: {sum(r['pass'] == 'True' for r in vr)}/{len(vr)} pass   "
              f"(valid JSON {sum(r['valid_json'] == 'True' for r in vr)}, "
              f"without code fences {sum(r['no_code_fences'] == 'True' for r in vr)})")


# ------------------------------------------------------------------ Task 1b: the rubric, used by the judge
RUBRIC = """Score each criterion from 1 to 5 (2 and 4 are between the levels described).
1. correctness: 5 = every question and every answer is factually correct; 3 = one question or answer is wrong or misleading; 1 = two or more are wrong.
2. one_correct_good_distractors: 5 = every question has exactly one correct option and three believable wrong ones; 3 = one question has a second defensible answer or an obviously silly distractor; 1 = several questions have more than one correct option or useless distractors.
3. clarity: 5 = every question is short, unambiguous and readable for a 6th-semester student; 3 = one or two questions are wordy or ambiguous; 1 = most questions are unclear.
4. difficulty_match: 5 = every difficulty label fits the question and the set has a mix (about 2 easy, 2 medium, 1 hard); 3 = labels missing for some questions or one or two clearly wrong; 1 = no labels, or labels unrelated to the questions.
5. format: 5 = valid JSON only, with 5 questions, 4 options each, an answer copied from the options, an explanation and a difficulty for every question; 3 = the content is all there but the JSON is wrapped in extra text or one field is missing or misnamed; 1 = not JSON, or most fields missing."""

JUDGE_PROMPT = """You are grading a multiple-choice quiz that an AI wrote for 6th-semester B.Sc. Data Science students on the topic "{topic}".
Use this rubric:
{rubric}

Here is the quiz output exactly as the AI returned it:
<<<
{output}
>>>

Check every answer yourself before scoring. Return ONLY JSON in this format:
{{"correctness": {{"score": 1, "reason": "..."}}, "one_correct_good_distractors": {{"score": 1, "reason": "..."}}, "clarity": {{"score": 1, "reason": "..."}}, "difficulty_match": {{"score": 1, "reason": "..."}}, "format": {{"score": 1, "reason": "..."}}}}"""


def judge():
    cl = client()
    rows = read_csv(JUDGE)
    done = {(r["version"], r["topic"]) for r in rows}
    for r in read_csv(RESULTS):
        if r["run"] != "1" or (r["version"], r["topic"]) in done:
            continue
        reply = complete(cl, JUDGE_PROMPT.format(topic=r["topic"], rubric=RUBRIC, output=r["output"]), temperature=0)
        data, _ = parse(reply)
        row = {"version": r["version"], "topic": r["topic"]}
        for c in CRITERIA:
            item = data.get(c, {}) if isinstance(data, dict) else {}
            row[c] = item.get("score", "") if isinstance(item, dict) else ""
            row[c + "_reason"] = item.get("reason", "") if isinstance(item, dict) else ""
        row["raw"] = "" if data else reply
        rows.append(row)
        write_csv(JUDGE, rows)
        print(f"judge {r['version']} | {r['topic'][:40]:40} | " + " ".join(str(row[c]) for c in CRITERIA))
        time.sleep(10)


# ------------------------------------------------------------------ Task 4a: human scoring sheet
def sheet():
    """Write a readable sheet of the 25 outputs and an empty human_scores.csv for my own scores."""
    lines = ["# Human scoring sheet (run 1 of every version and topic)", "", RUBRIC, ""]
    blank = []
    for r in read_csv(RESULTS):
        if r["run"] != "1":
            continue
        data, _ = parse(r["output"])
        body = json.dumps(data, indent=2, ensure_ascii=False) if data else r["output"]
        lines += [f"## {r['version']} | {r['topic']}", "", "```text", body, "```", ""]
        blank.append({"version": r["version"], "topic": r["topic"], **{c: "" for c in CRITERIA}, "notes": ""})
    (HERE / "human_scoring_sheet.md").write_text("\n".join(lines), encoding="utf-8")
    if HUMAN.exists() and any(row["correctness"] for row in read_csv(HUMAN)):
        print("human_scores.csv already has scores, not overwritten")
    else:
        write_csv(HUMAN, blank)
        print("wrote human_scoring_sheet.md and an empty human_scores.csv (fill in 1 to 5 for each criterion)")


# ------------------------------------------------------------------ Task 5: results, chart, comparison
def avg(rows, v):
    vals = [float(r[c]) for r in rows if r["version"] == v for c in CRITERIA if str(r.get(c, "")).strip()]
    return round(sum(vals) / len(vals), 2) if vals else None


def report():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    res, jud = read_csv(RESULTS), read_csv(JUDGE)
    hum = [r for r in read_csv(HUMAN) if all(str(r[c]).strip() for c in CRITERIA)]
    lines = ["| Version | Auto-check pass rate | Avg human score | Avg judge score | Consistency across 3 runs |",
             "|---|---|---|---|---|"]
    table = []
    for v in VERSIONS:
        vr = [r for r in res if r["version"] == v]
        passed = sum(r["pass"] == "True" for r in vr)
        same = sum(len({r["pass"] for r in vr if r["topic"] == t}) == 1 for t in TOPICS)
        h = avg(hum, v) if hum else None
        table.append((v, passed, len(vr), h, avg(jud, v), same))
        lines.append(f"| {v} | {passed}/{len(vr)} | {h if h is not None else 'pending'} | {avg(jud, v)} | "
                     f"{same}/5 topics gave the same check result in all 3 runs |")
    text = "\n".join(lines)
    print(text)

    if hum:
        diff = []
        jmap = {(r["version"], r["topic"]): r for r in jud}
        for h in hum:
            j = jmap.get((h["version"], h["topic"]))
            if j:
                diff += [(h["version"], h["topic"], c, int(h[c]), int(j[c])) for c in CRITERIA
                         if str(j[c]).strip() and abs(int(h[c]) - int(j[c])) > 1]
        outputs_differ = len({(d[0], d[1]) for d in diff})
        text += (f"\n\nHuman vs judge: {outputs_differ} of {len(hum)} outputs differ by more than 1 point on at least "
                 f"one criterion ({len(diff)} criterion scores in total).\n")
        text += "\n".join(f"- {v} | {t} | {c}: human {a}, judge {b}" for v, t, c, a, b in diff)
        print(text[text.index("Human vs judge"):])
    (HERE / "results_table.md").write_text(text + "\n", encoding="utf-8")

    fig, ax = plt.subplots(figsize=(7, 4))
    x = range(len(VERSIONS))
    judge_vals = [t[4] or 0 for t in table]
    if hum:
        ax.bar([i - 0.2 for i in x], [t[3] or 0 for t in table], 0.4, label="my score", color="#4c78a8")
        ax.bar([i + 0.2 for i in x], judge_vals, 0.4, label="LLM judge", color="#f58518")
        ax.legend()
    else:
        ax.bar(list(x), judge_vals, 0.5, label="LLM judge", color="#f58518")
        ax.legend()
    for i, t in enumerate(table):
        ax.text(i, -0.45, f"{t[1]}/{t[2]} pass", ha="center", fontsize=8, color="#444")
    ax.set_xticks(list(x), VERSIONS)
    ax.set_ylim(-0.7, 5.3)
    ax.set_ylabel("average rubric score (1 to 5)")
    ax.set_title("Average rubric score per prompt version (run 1, 5 topics, 5 criteria)")
    fig.tight_layout()
    fig.savefig(HERE / "scores_by_version.png", dpi=160)
    print("saved scores_by_version.png")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    steps = {"run": run, "check": check, "judge": judge, "sheet": sheet, "report": report}
    for name in (sys.argv[1:] or ["run", "check", "judge", "sheet", "report"]):
        steps[name]()
