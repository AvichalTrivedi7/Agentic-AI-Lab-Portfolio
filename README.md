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

## Which API I use, and why not OpenAI directly

The labs that call a language model use the **Google Gemini API on the free tier** (model `gemini-3.5-flash-lite`), called through the official **`openai` Python library**. Gemini offers an OpenAI-compatible endpoint, so the code is ordinary OpenAI Chat Completions code (Labs 3 and 4 use no language model and need no key; Lab 5 reaches the same endpoint through AutoGen's OpenAI model client):

```python
client = OpenAI(api_key=key, base_url="https://generativelanguage.googleapis.com/v1beta/openai/")
response = client.chat.completions.create(model="gemini-3.5-flash-lite", messages=[...])
```

I did this because the OpenAI API has no free tier (every call is billed against prepaid credits), and the course plan allows free tiers where paid APIs are not available. To run the same code on OpenAI, remove `base_url` and change the model name. For Lab 1, creating custom GPTs is no longer possible on personal ChatGPT accounts, so I used Google AI Studio's system instructions instead.

## Setup

Requires Python 3.10 or newer.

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
requirements.txt           openai, python-dotenv, semantic-kernel, fastapi, uvicorn, pandas, pytest, autogen
Lab1_Custom_Assistant/     Lab 1: persona, test prompts, results, evaluation, screenshots
Lab2_Chat_Completions_API/ Lab 2: notebook, terminal chat, outputs, screenshots
Lab3_FastAPI_DataScience/  Lab 3: FastAPI app, tests, openapi.json, data, screenshots, reflection
Lab4_SemanticKernel_FunctionChains/  Lab 4: plugin, service wrapper, main workflow, data, outputs, reflection
LCA1_unit1/                LCA 1: report (.docx), architecture diagram, prompt script and outputs
LCA2_Student_Performance_Agent/  LCA 2: notebook, README with tests and answers, diagram, outputs
Lab5_AutoGen_GroupChat/    Lab 5: notebook, personas, diagram, chat logs, screenshots, reflection
LCA3_MultiAgent_Sales_Design/  LCA 3: design README, config.yaml, diagram
```

## AI use

I used Claude's help in understanding and writing some aspects of the code, as well as in understanding and learning the labs efficiently.
