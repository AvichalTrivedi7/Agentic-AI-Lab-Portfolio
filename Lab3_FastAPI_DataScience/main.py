"""Lab 3: Student Marks Analysis API (FastAPI).

Run:   uvicorn main:app --reload      (from this folder)
Docs:  http://127.0.0.1:8000/docs     (Swagger UI)
       http://127.0.0.1:8000/redoc    (ReDoc)
       http://127.0.0.1:8000/openapi.json
"""
from enum import Enum
from pathlib import Path
from typing import Annotated

import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field, field_validator

DATA_FILE = Path(__file__).parent / "data" / "students.csv"
SUBJECTS = ["python", "statistics", "machine_learning", "dbms", "mathematics"]
PASS_MARK = 40

app = FastAPI(
    title="Student Marks Analysis API",
    version="1.0.0",
    description="Look up student marks, get descriptive statistics, find missing values and "
                "outliers, and analyse a new student's marks against the class.",
)


class Subject(str, Enum):
    """The subjects in the dataset. Swagger UI shows these as a drop-down list."""
    python = "python"
    statistics = "statistics"
    machine_learning = "machine_learning"
    dbms = "dbms"
    mathematics = "mathematics"


Mark = Annotated[float, Field(ge=0, le=100)]  # a mark must be between 0 and 100


class MarksInput(BaseModel):
    """Request body for POST /analyse."""
    name: str = Field(min_length=1, max_length=50, examples=["Riya"])
    marks: dict[str, Mark] = Field(
        examples=[{"python": 85, "statistics": 62, "machine_learning": 78, "dbms": 70}])

    @field_validator("marks")
    @classmethod
    def check_subjects(cls, marks):
        unknown = [s for s in marks if s not in SUBJECTS]
        if unknown:
            raise ValueError(f"unknown subject(s) {unknown}; use only {SUBJECTS}")
        if len(marks) < 2:
            raise ValueError("give marks for at least two subjects")
        return marks


# ---------- helpers ----------

def load_data() -> pd.DataFrame:
    """Read the CSV file. A missing or broken file becomes a clear 500 error."""
    if not DATA_FILE.exists():
        raise HTTPException(status_code=500, detail=f"dataset not found: {DATA_FILE.name}")
    try:
        return pd.read_csv(DATA_FILE)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"could not read the dataset: {e}")


def to_json_value(x):
    """pandas uses NaN for a missing mark; JSON has no NaN, so send null instead."""
    return None if pd.isna(x) else x


def grade(average: float) -> str:
    if average >= 80:
        return "A"
    if average >= 65:
        return "B"
    if average >= 50:
        return "C"
    if average >= PASS_MARK:
        return "D"
    return "F"


def describe(series: pd.Series) -> dict:
    """Descriptive statistics for one subject (missing marks are left out of the numbers)."""
    s = series.dropna()
    return {
        "count": int(s.count()),
        "missing": int(series.isna().sum()),
        "mean": round(float(s.mean()), 2),
        "median": float(s.median()),
        "std": round(float(s.std()), 2),
        "min": float(s.min()),
        "q1": float(s.quantile(0.25)),
        "q3": float(s.quantile(0.75)),
        "max": float(s.max()),
        "pass_rate_percent": round(float((s >= PASS_MARK).mean() * 100), 1),
    }


# ---------- endpoints ----------

@app.get("/", tags=["Home"])
def home():
    """Welcome message and a list of what the API can do."""
    df = load_data()
    return {
        "message": "Welcome to the Student Marks Analysis API",
        "dataset": {"file": DATA_FILE.name, "students": len(df), "subjects": SUBJECTS},
        "endpoints": {
            "GET /students": "list students (optional filter by minimum attendance)",
            "GET /students/{student_id}": "one student's marks, average and grade",
            "GET /stats": "descriptive statistics for one subject or all subjects",
            "GET /data-quality": "missing values and outliers (IQR rule)",
            "POST /analyse": "analyse new marks and compare them with the class",
        },
        "docs": "/docs",
    }


@app.get("/students", tags=["Data"])
def list_students(
    min_attendance: Annotated[int, Query(ge=0, le=100, description="only students with at least this attendance %")] = 0,
    limit: Annotated[int, Query(ge=1, le=100, description="maximum number of rows")] = 10,
):
    """List students, optionally only those with attendance at or above `min_attendance`."""
    df = load_data()
    df = df[df["attendance"] >= min_attendance].head(limit)
    rows = [{k: to_json_value(v) for k, v in row.items()} for row in df.to_dict("records")]
    return {"count": len(rows), "students": rows}


@app.get("/students/{student_id}", tags=["Data"])
def get_student(student_id: str):
    """One student's marks with their average and grade. Unknown ids return 404."""
    df = load_data()
    match = df[df["student_id"] == student_id.upper()]
    if match.empty:
        raise HTTPException(status_code=404, detail=f"no student with id {student_id}")
    row = match.iloc[0]
    marks = {s: to_json_value(row[s]) for s in SUBJECTS}
    given = [m for m in marks.values() if m is not None]
    average = round(sum(given) / len(given), 2) if given else None
    return {
        "student_id": row["student_id"],
        "name": row["name"],
        "attendance": int(row["attendance"]),
        "marks": marks,
        "missing_subjects": [s for s, m in marks.items() if m is None],
        "average": average,
        "grade": grade(average) if given else None,
    }


@app.get("/stats", tags=["Custom actions"])
def subject_statistics(subject: Subject | None = None):
    """Custom action 1: descriptive statistics (count, mean, median, std, quartiles, pass rate).

    Leave `subject` empty to get every subject."""
    df = load_data()
    chosen = [subject.value] if subject else SUBJECTS
    return {s: describe(df[s]) for s in chosen}


@app.get("/data-quality", tags=["Custom actions"])
def data_quality():
    """Custom action 2: find missing values and outliers.

    A mark is an outlier if it is below Q1 - 1.5 x IQR or above Q3 + 1.5 x IQR (the box plot rule)."""
    df = load_data()
    missing = {s: df.loc[df[s].isna(), "student_id"].tolist() for s in SUBJECTS}
    outliers = {}
    for s in SUBJECTS:
        q1, q3 = df[s].quantile(0.25), df[s].quantile(0.75)
        low, high = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
        bad = df[(df[s] < low) | (df[s] > high)]
        outliers[s] = {
            "allowed_range": [round(float(low), 2), round(float(high), 2)],
            "students": [{"student_id": r["student_id"], "mark": r[s]} for _, r in bad.iterrows()],
        }
    return {
        "rows": len(df),
        "missing_values": {s: ids for s, ids in missing.items() if ids},
        "total_missing": int(df[SUBJECTS].isna().sum().sum()),
        "outliers": outliers,
    }


@app.post("/analyse", tags=["Custom actions"])
def analyse_marks(data: MarksInput):
    """Custom action 3: analyse a new student's marks.

    Returns the average, grade, strongest and weakest subject, failed subjects, and how far each
    mark is from the class average for that subject."""
    df = load_data()
    marks = data.marks
    average = round(sum(marks.values()) / len(marks), 2)
    comparison = {}
    for s, m in marks.items():
        class_mean = round(float(df[s].mean()), 2)
        comparison[s] = {"mark": m, "class_average": class_mean,
                         "difference": round(m - class_mean, 2),
                         "above_class_average": m > class_mean}
    return {
        "name": data.name,
        "average": average,
        "grade": grade(average),
        "strongest_subject": max(marks, key=marks.get),
        "weakest_subject": min(marks, key=marks.get),
        "failed_subjects": [s for s, m in marks.items() if m < PASS_MARK],
        "compared_with_class": comparison,
    }
