# Lab 4 reflection

**Why did you select this particular application?**
My Lab 3 API assumed the data was already clean, but real marks files have duplicates, "absent", typos like 105 and empty cells. Cleaning, then calculating, then reporting is a natural sequence where each step needs the result of the one before. That made it a good fit for a function chain, and it continues the student marks theme of my earlier labs.

**What is the role of Semantic Kernel in your application?**
The kernel is the place where my functions are registered. The four functions are methods marked with `@kernel_function`, added to the kernel as the plugin `StudentData`, and every call goes through `kernel.invoke()` by plugin and function name. I did not use an LLM. Because the functions are registered with names and descriptions, an LLM planner or an agent could later find and call the same functions without changing them.

**What functions did you develop, and how are they connected?**
- `load_data`: checks and reads the CSV.
- `clean_data`: duplicates, text, impossible marks, missing values.
- `calculate_results`: averages, categories, weakest subject, class summary.
- `generate_summary`: writes the report.

They are connected by their input and output. Each one returns a JSON string with the records and a log, and the next one takes exactly that string as its `data` argument.

**How does the service wrapper manage function execution?**
`StudentAnalysisService` creates the kernel and registers the plugin once.
- `run_function` runs one function. It checks the name first and turns any error into a `ChainError` with the function's name and my own message.
- `run_chain` loops over a list of steps. It gives the file path to the first step and the previous output to every later step. It prints and saves every intermediate result, and it stops at the first failure.

The rest of `main.py` only talks to the wrapper, never to the kernel.

**How does function chaining improve data processing and automation?**
- One call does the whole job.
- The steps always run in the same order.
- Every intermediate result is saved, so I can see exactly what each step changed.
- The same chain works on a different file with no changes (I tested `students_small.csv`).
- Each function is still small and can be tested or reused on its own.

**What challenges did you encounter, and how did you resolve them?**
- Running `calculate_results` straight after `load_data` crashed with an unclear pandas error, because the marks were still text. I added a check that tells the user to run `clean_data` first.
- Semantic Kernel wraps errors from inside a function and also prints its own error message. I read the original message from the exception's cause and turned the kernel's logger down.
- I had to decide what to do with bad marks. I chose the subject median and log every change, because silently changing marks would be worse.

**How would you extend your application to solve a more complex data science problem?**
I would add a step that flags suspicious marks for a person to confirm instead of always filling them. I would also add a prediction step, for example a model that predicts the final grade from attendance and internal marks. Then I would expose the chain as an endpoint in my Lab 3 FastAPI service, and try an LLM through Ollama to pick which functions to run from a plain-English request.

## What failed, how I fixed it, what I would try next

The chain worked on the messy file the first time, but my error tests showed a gap. When I ran the steps in the wrong order, `calculate_results` received marks that were still text. My check only looked for missing values, so the data slipped through and pandas crashed with "dtype 'str' does not support operation 'mean'", which tells the user nothing. I added a check that every mark column is numeric, and the error now says to run `clean_data` first. A second problem was noise: Semantic Kernel printed its own error message for every failed function on top of mine, so I used the original exception message and turned down the kernel's logging. I also learned that cleaning is a decision: filling -4 with the median raised one student's average. Next I would flag such marks for a teacher to confirm, and expose the chain through my Lab 3 API.
