"""StudentDataPlugin: four native functions registered with Semantic Kernel.

Every function takes text and returns text, so the output of one can be passed straight into the next:
    load_data(file_path) -> clean_data(data) -> calculate_results(data) -> generate_summary(data)
Between steps the data is a JSON string: {"records": [...one dict per student...], "log": [...what each step did...]}.
"""
import json
from pathlib import Path
from typing import Annotated

import pandas as pd
from semantic_kernel.functions import kernel_function

SUBJECTS = ["python", "statistics", "machine_learning", "dbms", "mathematics"]
REQUIRED_COLUMNS = ["student_id", "name", "attendance"] + SUBJECTS
MAX_MARK = 100
LOW_ATTENDANCE = 75


def read_step_input(data: str) -> dict:
    """Check the JSON that the previous step produced."""
    try:
        payload = json.loads(data)
    except (json.JSONDecodeError, TypeError):
        raise ValueError("input is not valid JSON; pass the output of the previous step")
    if not isinstance(payload, dict) or not payload.get("records"):
        raise ValueError("input has no 'records'; pass the output of the previous step")
    return payload


def category(average: float) -> str:
    if average >= 80:
        return "Excellent"
    if average >= 65:
        return "Good"
    if average >= 50:
        return "Average"
    return "Needs support"


class StudentDataPlugin:
    """Load, clean, analyse and summarise a CSV file of student marks."""

    @kernel_function(name="load_data", description="Load student marks from a CSV file and check its columns.")
    def load_data(self, file_path: Annotated[str, "path to a CSV file of student marks"]) -> str:
        path = Path(file_path)
        if path.suffix.lower() != ".csv":
            raise ValueError(f"{path.name} is not a CSV file")
        if not path.exists():
            raise ValueError(f"file not found: {path.name}")
        try:
            df = pd.read_csv(path, dtype=str, keep_default_na=False)  # read everything as text; cleaning comes next
        except pd.errors.EmptyDataError:
            raise ValueError(f"{path.name} is empty")
        if df.empty:
            raise ValueError(f"{path.name} has a header but no rows")
        missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
        if missing_cols:
            raise ValueError(f"{path.name} is missing columns: {missing_cols}")
        log = [f"load_data: read {len(df)} rows and {len(df.columns)} columns from {path.name}"]
        return json.dumps({"records": df[REQUIRED_COLUMNS].to_dict("records"), "log": log})

    @kernel_function(name="clean_data", description="Clean the loaded records: duplicates, text and impossible marks, missing values.")
    def clean_data(self, data: Annotated[str, "JSON output of load_data"]) -> str:
        payload = read_step_input(data)
        log = payload.get("log", [])
        df = pd.DataFrame(payload["records"])

        df["name"] = df["name"].str.strip()
        before = len(df)
        df = df.drop_duplicates().reset_index(drop=True)
        if len(df) < before:
            log.append(f"clean_data: removed {before - len(df)} duplicate row(s)")

        df["attendance"] = pd.to_numeric(df["attendance"], errors="coerce")
        for s in SUBJECTS:
            numbers = pd.to_numeric(df[s], errors="coerce")
            for i in df.index[numbers.isna() & (df[s].str.strip() != "")]:
                log.append(f"clean_data: {df.at[i, 'student_id']} {s} = '{df.at[i, s]}' is not a number, treated as missing")
            outside = (numbers < 0) | (numbers > MAX_MARK)
            for i in df.index[outside]:
                log.append(f"clean_data: {df.at[i, 'student_id']} {s} = {numbers[i]:g} is outside 0 to {MAX_MARK}, treated as missing")
            numbers[outside] = None
            median = numbers.median()
            for i in df.index[numbers.isna()]:
                log.append(f"clean_data: {df.at[i, 'student_id']} {s} missing, filled with the subject median {median:g}")
            df[s] = numbers.fillna(median)
        log.append(f"clean_data: {len(df)} clean rows")
        return json.dumps({"records": df.to_dict("records"), "log": log})

    @kernel_function(name="calculate_results", description="Calculate each student's average, grade category and weakest subject, plus class statistics.")
    def calculate_results(self, data: Annotated[str, "JSON output of clean_data"]) -> str:
        payload = read_step_input(data)
        df = pd.DataFrame(payload["records"])
        # Marks must be numbers with nothing missing, which is what clean_data guarantees.
        if not all(pd.api.types.is_numeric_dtype(df[s]) for s in SUBJECTS):
            raise ValueError("marks are still text; run clean_data first")
        if df[SUBJECTS].isna().any().any():
            raise ValueError("marks still have missing values; run clean_data first")
        df["average"] = df[SUBJECTS].mean(axis=1).round(2)
        df["category"] = df["average"].apply(category)
        df["weakest_subject"] = df[SUBJECTS].idxmin(axis=1)
        class_summary = {
            "students": len(df),
            "class_average": round(float(df["average"].mean()), 2),
            "subject_averages": {s: round(float(df[s].mean()), 2) for s in SUBJECTS},
            "category_counts": df["category"].value_counts().to_dict(),
        }
        log = payload.get("log", []) + [f"calculate_results: averages and categories for {len(df)} students"]
        return json.dumps({"records": df.to_dict("records"), "class_summary": class_summary, "log": log})

    @kernel_function(name="generate_summary", description="Turn the calculated results into a plain-text performance report.")
    def generate_summary(self, data: Annotated[str, "JSON output of calculate_results"]) -> str:
        payload = read_step_input(data)
        if "class_summary" not in payload:
            raise ValueError("input has no 'class_summary'; run calculate_results first")
        df = pd.DataFrame(payload["records"])
        cs = payload["class_summary"]
        lines = ["STUDENT PERFORMANCE REPORT", "=" * 50,
                 f"Students: {cs['students']}    Class average: {cs['class_average']}", "",
                 "Students per category:"]
        for name in ["Excellent", "Good", "Average", "Needs support"]:
            lines.append(f"  {name:<15}{cs['category_counts'].get(name, 0)}")
        lines += ["", "Subject averages (weakest first):"]
        for s, avg in sorted(cs["subject_averages"].items(), key=lambda kv: kv[1]):
            lines.append(f"  {s:<18}{avg}")
        lines += ["", "Top 3 students:"]
        for _, r in df.nlargest(3, "average").iterrows():
            lines.append(f"  {r['student_id']} {r['name']:<10}{r['average']}")
        support = df[df["category"] == "Needs support"]
        lines += ["", "Need support (average below 50):"]
        lines += [f"  {r['student_id']} {r['name']:<10}{r['average']}, weakest: {r['weakest_subject']}"
                  for _, r in support.iterrows()] or ["  none"]
        low = df[df["attendance"] < LOW_ATTENDANCE]
        lines += ["", f"Attendance below {LOW_ATTENDANCE}%:"]
        lines += [f"  {r['student_id']} {r['name']:<10}{r['attendance']:g}%" for _, r in low.iterrows()] or ["  none"]
        lines += ["", "Data processing log:"] + [f"  - {entry}" for entry in payload.get("log", [])]
        return "\n".join(lines)
