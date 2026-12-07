# Lab 3: Student Marks Analysis API (FastAPI, custom actions and OpenAPI)

Avichal Trivedi, 24215206, B.Sc. Data Science and Artificial Intelligence (Hons.)

## Problem statement and objectives

A teacher with a spreadsheet of marks keeps asking the same questions: what is the class average in a subject, who has missing marks, which marks look wrong, and how does a new student compare with the class. I built a small REST API that answers these questions, so any program (or an AI agent, from Unit 2 on) can call it instead of someone opening the spreadsheet.

Objectives:
- serve the dataset through GET endpoints;
- add data science custom actions: descriptive statistics, missing value and outlier detection, and analysis of new marks;
- validate every input and return clear errors;
- document the API automatically with OpenAPI and test it in Swagger UI.

No API key or paid service is needed. Everything runs on my laptop.

## Dataset

`data/students.csv`: 40 students with `student_id`, `name`, `attendance` (%) and marks out of 100 in `python`, `statistics`, `machine_learning`, `dbms` and `mathematics`.

The data is made up. I generated it with a fixed random seed so that I could test with known problems in it, and so that no real student's marks are published. It has 9 missing marks (students S005, S018 and S031 each miss three subjects) and two very low marks put in on purpose (S013 has 9 in mathematics, S026 has 12 in machine learning).

## How to run

From the repository folder, after the setup in the main README:

```bash
pip install -r Lab3_FastAPI_DataScience/requirements.txt
cd Lab3_FastAPI_DataScience
uvicorn main:app --reload
```

Then open:
- http://127.0.0.1:8000/docs for Swagger UI (try every endpoint here);
- http://127.0.0.1:8000/redoc for ReDoc;
- http://127.0.0.1:8000/openapi.json for the OpenAPI specification.

Run the tests with `pytest -v` in the same folder. `python export_openapi.py` saves the specification to `openapi.json`.

## Endpoints and custom actions

| Method | Endpoint | What it does |
|---|---|---|
| GET | `/` | welcome message, dataset size and a list of the endpoints |
| GET | `/students?min_attendance=&limit=` | list students, optionally only those with attendance at or above a value |
| GET | `/students/{student_id}` | one student's marks, missing subjects, average and grade |
| GET | `/stats?subject=` | **custom action 1:** count, missing, mean, median, standard deviation, min, quartiles, max and pass rate, for one subject or all |
| GET | `/data-quality` | **custom action 2:** missing values per subject, and outliers by the IQR (box plot) rule: below Q1 - 1.5 x IQR or above Q3 + 1.5 x IQR |
| POST | `/analyse` | **custom action 3:** takes a name and marks, returns the average, grade, strongest and weakest subject, failed subjects, and the difference from the class average in each subject |

Grades: A from 80, B from 65, C from 50, D from 40, F below 40 (the pass mark).

**Validation and errors.**
- A mark must be a number from 0 to 100 (`Field(ge=0, le=100)`).
- `/analyse` needs at least two subjects, all from the list.
- `subject` in `/stats` is an Enum, so Swagger UI shows a drop-down list and any other value is rejected.
- `limit` and `min_attendance` have ranges.
- An unknown student id returns 404, and a missing or broken data file returns a clear 500 error instead of a crash.
- Missing marks are sent as `null`, because pandas stores them as NaN and JSON has no NaN.

## Sample inputs and outputs

All of these are real responses from my API (also visible in the screenshots).

`GET /stats?subject=python`
```json
{"python": {"count": 37, "missing": 3, "mean": 67.08, "median": 67.0, "std": 9.88, "min": 46.0, "q1": 60.0, "q3": 75.0, "max": 84.0, "pass_rate_percent": 100.0}}
```

`POST /analyse` with `{"name": "Riya", "marks": {"python": 85, "statistics": 62, "machine_learning": 78, "dbms": 70}}`
```json
{"name": "Riya", "average": 73.75, "grade": "B", "strongest_subject": "python", "weakest_subject": "statistics", "failed_subjects": [],
 "compared_with_class": {"python": {"mark": 85.0, "class_average": 67.08, "difference": 17.92, "above_class_average": true},
                         "statistics": {"mark": 62.0, "class_average": 67.81, "difference": -5.81, "above_class_average": false}, "...": "..."}}
```

`GET /data-quality` (part)
```json
{"rows": 40, "missing_values": {"python": ["S005", "S018", "S031"], "statistics": ["S005", "S018", "S031"], "dbms": ["S005", "S018", "S031"]}, "total_missing": 9,
 "outliers": {"machine_learning": {"allowed_range": [40.25, 96.25], "students": [{"student_id": "S026", "mark": 12.0}, {"student_id": "S031", "mark": 100.0}]},
              "mathematics": {"allowed_range": [38.5, 98.5], "students": [{"student_id": "S013", "mark": 9.0}]}, "...": "..."}}
```

Invalid inputs:

| Request | Status | Response |
|---|---|---|
| `GET /students/S999` | 404 | `{"detail": "no student with id S999"}` |
| `GET /stats?subject=art` | 422 | "Input should be 'python', 'statistics', 'machine_learning', 'dbms' or 'mathematics'" |
| `POST /analyse` with `"python": 120` | 422 | "Input should be less than or equal to 100" |
| `POST /analyse` with only one subject | 422 | "give marks for at least two subjects" |

## Testing

`test_main.py` has 14 tests: 7 with valid inputs and 7 with invalid inputs (unknown student, unknown subject, a mark above 100, text instead of a number, only one subject, a limit of 0). All 14 pass. I also ran every endpoint by hand in Swagger UI.

## Results and what I learned

- **The outlier rule found both marks I put in** (9 in mathematics, 12 in machine learning). It also flagged S031's 100 in machine learning, which is a valid mark. An outlier is only an unusual value, and a person still has to decide whether it is an error. That is why the action reports outliers and does not delete them.
- **Validation happens in layers.** When I sent `{"python": 120, "art": 50}`, the API reported only the 120. Pydantic checks each mark's range first, and my check for unknown subjects runs only after that passes. So a user may have to fix errors one at a time.
- **Missing marks change the average.** S005 has only two of five marks, so their average of 56.5 is based on two subjects. The response lists the missing subjects so this is visible.
- **Gaps in the OpenAPI specification.** It is generated from my code, so it stays correct when the code changes. But my endpoints return plain dictionaries without response models, so Swagger UI and ReDoc show the response type only as "string" or null. Request bodies are fully described because I used a Pydantic model for them.

## Screenshots

| File | Shows |
|---|---|
| [screenshots/01_swagger_overview.png](screenshots/01_swagger_overview.png) | all endpoints in Swagger UI |
| [screenshots/02_get_home.png](screenshots/02_get_home.png) | the home endpoint |
| [screenshots/03_get_stats.png](screenshots/03_get_stats.png) | custom action 1: statistics for python |
| [screenshots/04_get_data_quality.png](screenshots/04_get_data_quality.png) | custom action 2: missing values and outliers |
| [screenshots/05_post_analyse.png](screenshots/05_post_analyse.png) | custom action 3: analysing new marks |
| [screenshots/06_post_analyse_invalid.png](screenshots/06_post_analyse_invalid.png) | a mark of 120 rejected with 422 |
| [screenshots/07_get_student_not_found.png](screenshots/07_get_student_not_found.png) | an unknown student id rejected with 404 |
| [screenshots/08_redoc.png](screenshots/08_redoc.png) | the ReDoc documentation |
| [screenshots/09_openapi_json.png](screenshots/09_openapi_json.png) | the raw OpenAPI specification |

My reflection is in [reflection.md](reflection.md).

## Files

```text
main.py              the FastAPI application
test_main.py         14 tests with valid and invalid inputs
export_openapi.py    saves the generated specification to openapi.json
openapi.json         the OpenAPI 3.1 specification
requirements.txt     fastapi, uvicorn, pandas, httpx, pytest
data/students.csv    the dataset
screenshots/         Swagger UI, ReDoc and openapi.json
reflection.md        my learning reflection
```
