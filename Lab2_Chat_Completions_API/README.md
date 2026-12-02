# Lab 2: Chat Completions API with Python

## Objective

Build an AI assistant in Python with the Chat Completions API: load the API key securely, support single-turn and multi-turn conversations, keep conversational memory, handle errors, and test it with different queries.

I built PyMentor from Lab 1 (a Python tutor for beginners) in code, using the same instructions as the system prompt.

## How it works

```text
your question
     |
     v
check_input()  ->  empty or too long?  ->  message, no API call
     |
     v
messages = [system prompt] + [last 10 exchanges] + [new question]
     |
     v
call_model()  ->  client.chat.completions.create(model, messages)
     |                 | error?  400/401: report, no retry
     |                 |         429 / network: wait and retry
     v
reply  ->  stored in history (question + answer together)
```

| Requirement | Where |
|---|---|
| Secure API key (Colab Secrets or environment variables) | notebook section 1, `get_api_key()`; `chat_cli.py`, `make_client()` |
| Single-turn conversation | notebook section 3, `ask_once()` |
| Multi-turn conversation with memory | notebook section 4, `ChatSession` |
| Exception handling | notebook section 2, `call_model()` and `check_input()`; tested in section 5 |
| Testing with different queries | notebook section 6 |

**About the API.** I use the official `openai` library and the Chat Completions format, pointed at Gemini's OpenAI-compatible endpoint, because the OpenAI API has no free tier and the course plan allows free tiers. Switching to OpenAI means changing `BASE_URL` and `MODEL` only.

## How to run

**On Google Colab**
1. Open `lab2_chat_assistant.ipynb` in Colab (File > Upload notebook, or open it from GitHub).
2. Click the key icon in the left sidebar, add a secret named `GEMINI_API_KEY` with your key (free at [aistudio.google.com](https://aistudio.google.com)), and allow notebook access.
3. Runtime > Run all.

**On a laptop**
1. Follow the setup in the main README (venv, `pip install -r requirements.txt`, key in `.env` in the repository root).
2. Open the notebook in VS Code or Jupyter and run all cells, or
3. for a live chat in the terminal:

```bash
cd Lab2_Chat_Completions_API
python chat_cli.py
```

Commands in the terminal chat: `reset` clears the memory, `save` writes the chat to `outputs/cli_chat.json`, `quit` exits.

## Results

Pending: filled in from the executed notebook.

## Files

```text
lab2_chat_assistant.ipynb   the full lab: key loading, single-turn, multi-turn, memory, errors, tests
chat_cli.py                 the same assistant as a terminal chat, for the live demo
outputs/                    saved conversations and test results (JSON)
screenshots/                output screenshots
```
