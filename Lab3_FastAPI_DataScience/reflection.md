# Lab 3 reflection

**Why did you select this particular application?**
I already built a Student Performance Agent in LCA 2, where the model called Python functions for averages and the weakest subject. Marks data is also something I understand without needing domain knowledge. So I chose a student marks API: it continues that work, and the questions it answers (averages, missing marks, unusual marks, comparing a student with the class) are real questions a teacher asks.

**How does your API address a data science problem?**
It turns a raw CSV into answers. It gives descriptive statistics per subject. It checks data quality by counting missing values and finding outliers with the IQR rule. It also analyses new data against the class: average, grade, and how far each mark is from the class mean. These are the first steps of any analysis, and the API makes them repeatable for any program that calls it.

**What custom actions did you implement?**
- `GET /stats`: descriptive statistics.
- `GET /data-quality`: missing values and IQR outliers.
- `POST /analyse`: average, grade, strongest and weakest subject, failed subjects, and a comparison with the class average.

**What is the significance of the OpenAPI specification?**
It is a machine-readable description of every endpoint: its path, parameters, request body, allowed values and possible responses. FastAPI builds it from my code, so it never goes out of date. Swagger UI and ReDoc are generated from it. It also matters for the rest of this course: an AI agent or a tool such as Semantic Kernel can read an OpenAPI file and know how to call my API without me writing any extra code.

**What challenges did you encounter, and how did you resolve them?**
- pandas stores a missing mark as NaN, which is not valid JSON, so I convert it to `null` before returning a row.
- When I tested invalid input, a body with a mark of 120 and an unknown subject reported only the 120. I learned that Pydantic checks each value first and my own validator runs afterwards, so errors can come one at a time.
- The outlier check flagged a valid 100. I decided the API should report outliers and not remove them.

**What improvements would you make in the future?**
I would add response models, so the specification also describes what each endpoint returns (now it shows only "string"). I would collect all validation errors in one response, and add an endpoint to upload a new CSV. I would also mark averages that are based on fewer than three subjects.

## What failed, how I fixed it, what I would try next

The API worked early, so most of what failed showed up in testing, not in running the code. My first worry was missing marks: pandas uses NaN, and JSON cannot carry it, so I added a small function that turns NaN into null. Testing with bad input showed two weaker spots. First, a request with two mistakes reported only one of them, because Pydantic stops at the range check before my subject check runs. Second, the outlier rule flagged a perfect score of 100 as unusual, which taught me that a statistical rule finds unusual values, not wrong ones. I kept both behaviours but documented them in the README. The generated documentation also showed my responses only as "string", because I return plain dictionaries. Next I would add Pydantic response models so the OpenAPI file describes the outputs too, and then let the Semantic Kernel service from Lab 4 call this API as a tool.
