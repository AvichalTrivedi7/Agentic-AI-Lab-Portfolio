"""Tests for the API with valid and invalid inputs. Run: pytest -v (from this folder)."""
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


# ----- valid inputs -----

def test_home():
    r = client.get("/")
    assert r.status_code == 200
    assert r.json()["dataset"]["students"] == 40


def test_list_students_with_filter():
    r = client.get("/students", params={"min_attendance": 90, "limit": 5})
    assert r.status_code == 200
    assert all(s["attendance"] >= 90 for s in r.json()["students"])


def test_student_with_missing_marks():
    r = client.get("/students/s005")  # lower-case id should still work
    assert r.status_code == 200
    assert r.json()["missing_subjects"] == ["python", "statistics", "dbms"]


def test_stats_one_subject():
    r = client.get("/stats", params={"subject": "python"})
    assert r.status_code == 200
    assert r.json()["python"]["missing"] == 3


def test_data_quality_finds_low_outliers():
    r = client.get("/data-quality")
    outliers = r.json()["outliers"]
    assert {"student_id": "S013", "mark": 9.0} in outliers["mathematics"]["students"]
    assert {"student_id": "S026", "mark": 12.0} in outliers["machine_learning"]["students"]


def test_analyse_valid_marks():
    body = {"name": "Riya", "marks": {"python": 85, "statistics": 62, "machine_learning": 78, "dbms": 70}}
    r = client.post("/analyse", json=body)
    assert r.status_code == 200
    data = r.json()
    assert data["average"] == 73.75
    assert data["grade"] == "B"
    assert data["weakest_subject"] == "statistics"


def test_analyse_failed_subject():
    r = client.post("/analyse", json={"name": "Om", "marks": {"python": 35, "dbms": 60}})
    assert r.json()["failed_subjects"] == ["python"]


# ----- invalid inputs -----

def test_unknown_student_returns_404():
    assert client.get("/students/S999").status_code == 404


def test_unknown_subject_in_stats_returns_422():
    assert client.get("/stats", params={"subject": "art"}).status_code == 422


def test_mark_above_100_returns_422():
    r = client.post("/analyse", json={"name": "X", "marks": {"python": 120, "dbms": 50}})
    assert r.status_code == 422


def test_unknown_subject_in_body_returns_422():
    r = client.post("/analyse", json={"name": "X", "marks": {"python": 70, "art": 50}})
    assert r.status_code == 422
    assert "unknown subject" in r.text


def test_only_one_subject_returns_422():
    r = client.post("/analyse", json={"name": "X", "marks": {"python": 70}})
    assert r.status_code == 422


def test_text_instead_of_number_returns_422():
    r = client.post("/analyse", json={"name": "X", "marks": {"python": "seventy", "dbms": 50}})
    assert r.status_code == 422


def test_bad_query_value_returns_422():
    assert client.get("/students", params={"limit": 0}).status_code == 422
