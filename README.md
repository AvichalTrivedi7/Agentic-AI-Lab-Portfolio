# Agentic AI Lab Portfolio

My lab work for **BDA403-6N Agentic AI** (B.Sc. Data Science, VI semester, CHRIST (Deemed to be University), Delhi NCR Campus).
Avichal Trivedi

Each lab has its own folder with the code, a README on how to run it, output screenshots, my observations and a short reflection.

| Lab | Folder | What I built |
|---|---|---|
| 1 | [Lab1_Custom_Assistant](Lab1_Custom_Assistant/) | PyMentor, a custom Python tutor assistant with a persona, instructions and constraints, built in Google AI Studio, tested with eight prompts and refined over four versions |
| 2 | [Lab2_Chat_Completions_API](Lab2_Chat_Completions_API/) | The same assistant in Python with the Chat Completions API: secure key handling, single-turn and multi-turn chat, conversation memory and error handling |

## Which API I use, and why not OpenAI directly

Both labs use the **Google Gemini API on the free tier** (model `gemini-3.5-flash-lite`), called through the official **`openai` Python library**. Gemini offers an OpenAI-compatible endpoint, so the code is ordinary OpenAI Chat Completions code:

```python
client = OpenAI(api_key=key, base_url="https://generativelanguage.googleapis.com/v1beta/openai/")
response = client.chat.completions.create(model="gemini-3.5-flash-lite", messages=[...])
```

I did this because the OpenAI API has no free tier (every call is billed against prepaid credits), and the course plan allows free tiers where paid APIs are not available. To run the same code on OpenAI, remove `base_url` and change the model name. For Lab 1, creating custom GPTs is no longer possible on personal ChatGPT accounts, so I used Google AI Studio's system instructions instead. Full reasoning: [docs/DECISIONS.md](docs/DECISIONS.md).

## Setup

Requires Python 3.10 or newer.

```bash
git clone <this repository>
cd <repository folder>
python -m venv .venv
.venv\Scripts\activate          # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
```

Then get a free API key from [Google AI Studio](https://aistudio.google.com) (Get API key), copy `.env.example` to `.env` and paste the key there:

```text
GEMINI_API_KEY=your_key_here
```

On Google Colab, add the key under the key icon (Secrets) with the name `GEMINI_API_KEY` instead.

## Keeping the key safe

- The key is never written in any code file or notebook.
- `.env` is listed in `.gitignore`, so git never uploads it. Only `.env.example` (with a placeholder) is in the repository.
- On Colab the key lives in Colab Secrets, which are stored in my Google account, not in the notebook.

## Repository layout

```text
README.md                  this file
requirements.txt           openai, python-dotenv
.env.example               template for the API key
docs/
  BRIEF.md                 the lab brief as given, plus the Lab Portfolio rubric
  DECISIONS.md             every decision I made and why
  STUDY_GUIDE.md           how everything works in plain words, and viva questions
Lab1_Custom_Assistant/
Lab2_Chat_Completions_API/
```

## AI use

I used Claude's help in understanding and writing some aspects of the code, as well as in understanding and learning the labs efficiently.
