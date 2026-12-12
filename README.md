# Agentic AI Lab Portfolio

My lab work for **BDA403-6N Agentic AI**, B.Sc. Data Science and Artificial Intelligence (Hons.), VI semester, CHRIST (Deemed to be University), Delhi NCR Campus.
Avichal Trivedi

Each lab and activity has its own folder with the code or report, output screenshots and my observations.

| Work | Folder | What I built |
|---|---|---|
| Lab 1 | [Lab1_Custom_Assistant](Lab1_Custom_Assistant/) | PyMentor, a custom Python tutor assistant with a persona, instructions and constraints, built in Google AI Studio, tested with eight prompts and refined over four versions |
| Lab 2 | [Lab2_Chat_Completions_API](Lab2_Chat_Completions_API/) | The same assistant in Python with the Chat Completions API: secure key handling, single-turn and multi-turn chat, conversation memory and error handling |
| LCA 1 | [LCA1_unit1](LCA1_unit1/) | A report (Word file), not code: the design of PyMentor Agent (architecture, reasoning, planning, memory, actions) and a comparison of zero-shot, role-based and structured prompts. The script that ran the three prompts and its saved outputs are in the folder too. |
| Lab 3 | [Lab3_FastAPI_DataScience](Lab3_FastAPI_DataScience/) | A Student Marks Analysis API in FastAPI: GET and POST endpoints, three data science custom actions (descriptive statistics, missing values and outliers, analysing new marks), input validation, the generated OpenAPI specification and 14 tests |
| Lab 4 | [Lab4_SemanticKernel_FunctionChains](Lab4_SemanticKernel_FunctionChains/) | A Semantic Kernel plugin with four native functions and a service wrapper that chains them: load a messy marks file, clean it, calculate results and write a report, with every intermediate output saved |
| LCA 2 | [LCA2_Student_Performance_Agent](LCA2_Student_Performance_Agent/) | A Student Performance Agent: three native Python functions with JSON schemas, function calling (the model picks the function, my code runs it), Semantic Kernel with a plugin and a semantic function, and five test scenarios |
| Lab 5 | [Lab5_AutoGen_GroupChat](Lab5_AutoGen_GroupChat/) | An Academic Learning Assistant in AutoGen: a Tutor, a QuizGenerator and an Evaluator in a group chat with termination conditions, a message limit, a consolidated final response and seven logged test runs |
| LCA 3 | [LCA3_MultiAgent_Sales_Design](LCA3_MultiAgent_Sales_Design/) | A design (not run) of a six-agent AutoGen team that turns a sales CSV into a report: each agent's type, model, responsibility, input and output, the team type, a config file and a diagram |
| Lab 6 | [Lab6](Lab6/) | A CrewAI placement crew (Job Market Analyst, Skill Gap Advisor, Study Plan Coach) that turns a job post into a 2-week plan, run with sequential and hierarchical processes (Placement Officer as manager), with callbacks, a log file, usage metrics and a report |
| Lab 7 | [Lab7](Lab7/) | A behavior tree for a campus delivery robot in py_trees: selector, sequences, blackboard, Inverter and Retry decorators, four ticked scenarios and a BT vs FSM comparison |
| LCA 4 | [LCA4_Safe_Robot_Brain](LCA4_Safe_Robot_Brain/) | A paper design of a canteen order robot: back-chaining, a 28-node behavior tree, three traced situations, two guardrails, a control barrier and two tools |
| Lab 8 | [Lab8](Lab8/) | CampusBot, a help-desk assistant with seven tools, a control barrier layer (step, privacy, time, quota, confirmation), an action log and unsafe prompts tested with and without the barriers |
| Lab 9 | [Lab9](Lab9/) | A RAG document assistant with LangChain, local MiniLM embeddings and Chroma over three public PDFs (302 pages): cited answers, "could not find" for unknown questions, a 10-question evaluation, a no-RAG comparison and six retrieval settings |
| LCA 5 | [LCA5_Campus_Assistant_Plan](LCA5_Campus_Assistant_Plan/) | A paper plan for a placement prep assistant: persona, four memory types, memory compression, chunking, embedding ranking, a RAG pipeline, prompt scoring and deployment |
| Lab 10 | [Lab10](Lab10/) | Five prompt versions for an MCQ quiz generator, 75 runs with automatic checks, an LLM-as-judge with a 5-criterion rubric, and a results table and chart |

## Which API I use, and why not OpenAI directly

The labs that call a language model use the **Google Gemini API on the free tier** (model `gemini-3.5-flash-lite`), called through the official **`openai` Python library**. Gemini offers an OpenAI-compatible endpoint, so the code is ordinary OpenAI Chat Completions code (Labs 3 and 4 use no language model and need no key; Labs 5, 6 and 9 reach Gemini through AutoGen, CrewAI and LangChain; Lab 7 uses no model):

```python
client = OpenAI(api_key=key, base_url="https://generativelanguage.googleapis.com/v1beta/openai/")
response = client.chat.completions.create(model="gemini-3.5-flash-lite", messages=[...])
```

I did this because the OpenAI API has no free tier (every call is billed against prepaid credits), and the course plan allows free tiers where paid APIs are not available. To run the same code on OpenAI, remove `base_url` and change the model name. For Lab 1, creating custom GPTs is no longer possible on personal ChatGPT accounts, so I used Google AI Studio's system instructions instead.

## Setup

Requires Python 3.10 or newer. Labs 6 (CrewAI) and 9 (LangChain RAG) are run on Python 3.13 in their own virtual environments; their READMEs show how.

```bash
git clone <this repository>
cd <repository folder>
python -m venv .venv
.venv\Scripts\activate          # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
```

Then get a free API key from [Google AI Studio](https://aistudio.google.com) (Get API key), and create a file named `.env` in the repository folder with this one line:

```text
GEMINI_API_KEY=your_key_here
```

On Google Colab, add the key under the key icon (Secrets) with the name `GEMINI_API_KEY` instead.

## Keeping the key safe

- The key is never written in any code file or notebook.
- `.env` stays on my laptop. Git is set to ignore it, so it is never uploaded.
- On Colab the key lives in Colab Secrets, which are stored in my Google account, not in the notebook.

## Repository layout

```text
README.md                  this file
requirements.txt           packages for Labs 1 to 5, 7, 8 and 10 (Labs 6 and 9 have their own, see their READMEs)
Lab1_Custom_Assistant/     Lab 1: persona, test prompts, results, evaluation, screenshots
Lab2_Chat_Completions_API/ Lab 2: notebook, terminal chat, outputs, screenshots
Lab3_FastAPI_DataScience/  Lab 3: FastAPI app, tests, openapi.json, data, screenshots, reflection
Lab4_SemanticKernel_FunctionChains/  Lab 4: plugin, service wrapper, main workflow, data, outputs, reflection
LCA1_unit1/                LCA 1: report (.docx), architecture diagram, prompt script and outputs
LCA2_Student_Performance_Agent/  LCA 2: notebook, README with tests and answers, diagram, outputs
Lab5_AutoGen_GroupChat/    Lab 5: notebook, personas, diagram, chat logs, screenshots, reflection
LCA3_MultiAgent_Sales_Design/  LCA 3: design README, config.yaml, diagram
Lab6/                      Lab 6: CrewAI crew, outputs of both runs, screenshots, report PDF
Lab7/                      Lab 7: behavior tree, scenario outputs, tree diagram, screenshots
LCA4_Safe_Robot_Brain/     LCA 4: README, behavior tree, PDF
Lab8/                      Lab 8: assistant with barriers, actions_log.csv, test outputs, screenshots
Lab9/                      Lab 9: RAG script, docs/ (PDFs), evaluation outputs, screenshots
LCA5_Campus_Assistant_Plan/  LCA 5: README, pipeline diagram, PDF
Lab10/                     Lab 10: prompts/, results.csv, judge scores, chart
```

## AI use

I used Claude's help in understanding and writing some aspects of the code, as well as in understanding and learning the labs efficiently.
