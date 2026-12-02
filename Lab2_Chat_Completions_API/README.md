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
     |                 |         429 / 503 / network: wait and retry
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

All results come from the executed notebook (run on 2 December 2026 with `gemini-3.5-flash-lite`, 0 errors). The notebook on GitHub shows every output; the saved conversations are in [outputs/](outputs/).

| What I tested | What happened |
|---|---|
| Key loading | "API key loaded from the environment (.env)." The key appears in no file in the repository. |
| Single-turn | Answered "what does `len()` do" in a few lines with an example. |
| Single-turn has no memory | Told it my name in one call, asked in a second call: "You haven't told me your name yet." |
| Multi-turn memory | Same two messages in one `ChatSession`: "Your name is Avichal, and you are learning pandas." |
| Follow-up questions | In the debugging chat it understood "if I change it to range(0, 3) will it work?" from the earlier code ("Yes, `range(0, 3)` will work because it generates the indices 0, 1, and 2"), then showed the loop without an index. |
| Memory window (`max_turns=2`) | After two more exchanges, "What is my name?" got "I do not know your name yet." The counter shows only 4 remembered messages are sent. |
| Empty input / too long input | Rejected before any API call: "Please type a question." / "That message is too long (4001 characters, limit 4000)." |
| Wrong API key | `[Error 400] Request rejected: Please pass a valid API key`, returned `None`, no crash |
| Wrong model name | `NotFoundError: models/gemini-does-not-exist is not found...`, no crash |
| Session after errors | The same chat still answered "Your name is Avichal." |
| Rate limit (real, not staged) | During the test queries the free tier returned 429 once: `[Retry] RateLimitError, waiting 5 s (attempt 1 of 3)`, then the call worked. |
| Six test queries | Correct answers for `==` vs `is`, the `TypeError` from `'Age: ' + 20`, and finding missing values with `isnull().sum()`. Refused to write the full prime number program and gave steps instead. Declined the movie question in two lines. Answered the loop question in Hinglish. |

### Problems I found, and what I did

My first run of this notebook used the version 2 instructions from Lab 1. It showed two problems:

- My English follow-up "Ok so if I change it to range(0, 3) will it work?" got a Hinglish answer, and so did "Hi, I am Avichal. What does .append() do in a list?" in the terminal chat. The "reply in the student's language" rule reacted to casual English and to an Indian name.
- "My name is Avichal." on its own got the off-topic reply ("I only help with Python programming...").

I fixed both in Lab 1 (versions 3 and 4, see [../Lab1_Custom_Assistant/evaluation.md](../Lab1_Custom_Assistant/evaluation.md)) and re-ran this notebook. The results above are from that re-run with version 4: English questions now get English answers and the introduction gets "Hello Avichal, what Python question do you have today?".

Issues still open:

- In a later terminal chat with version 4 (screenshot `04_cli_chat.png`), the first "What is my name?" got the off-topic reply ("I only help with Python programming..."). Asking again got "Your name is Avichal, as you mentioned earlier." So the memory worked (the name was in the history), but the off-topic rule sometimes treats a question about the conversation as off-topic. The next fix would be one line in the instructions saying questions about the conversation itself are allowed, plus a test prompt for it.
- The missing values example uses `df` without creating it, and the prime number answer writes `$n$` (maths formatting that shows up as plain text in a notebook).

## Screenshots

The notebook screenshots are from a second run on Google Colab on the same day, so some answers are worded slightly differently from the saved notebook outputs. The behaviour is the same.

| File | Shows |
|---|---|
| [screenshots/01_memory.png](screenshots/01_memory.png) | a single-turn call (notebook section 3) |
| [screenshots/01b_name_test.png](screenshots/01b_name_test.png) | single-turn forgets the name ("You have not told me your name yet."), start of section 4 |
| [screenshots/02_errors.png](screenshots/02_errors.png) | the exception handling tests (notebook section 5) |
| [screenshots/03_test_queries.png](screenshots/03_test_queries.png) | some of the six test queries (notebook section 6) |
| [screenshots/04_cli_chat.png](screenshots/04_cli_chat.png) | a live chat in the terminal with `chat_cli.py`, including the off-topic reply to "What is my name?" described above |

## Learning outcomes

- The Chat Completions API is stateless. Every request has to carry all the context: the system prompt, the remembered history and the new message.
- Memory is a list my program manages. A sliding window keeps requests small but forgets older details, which I could see in the `max_turns=2` test.
- Errors are of two kinds: permanent ones (wrong key, wrong model) that must be reported, and temporary ones (429 rate limit, 503 overload, network) that are worth retrying after a wait.
- The same code works with OpenAI and Gemini because Gemini offers an OpenAI-compatible endpoint, but the details differ (a wrong key is 400 on Gemini and 401 on OpenAI, and Gemini wraps the error message in a list).
- API keys belong in Colab Secrets or a `.env` file listed in `.gitignore`, never in code.

## Reflection

The first problem was hard to see: when Gemini returned 503 ("high demand"), my program just looked frozen, because the `openai` library retries twice on its own before raising the error. I set `max_retries=0` so that every retry happens in my `call_model` function and is printed. The second problem was the error text: a wrong key only showed "Error code: 400", because Gemini wraps the error body in a list. I wrote `error_detail` to pull out the real message, "Please pass a valid API key". I also learned that Gemini answers a wrong key with 400, not 401 like OpenAI, so I catch both. While testing the memory window I found a bug: with a small window, the remembered part could start with an answer whose question had been cut off. Now I store each question and answer together. Next I would fix the off-topic name bug and try summary memory.

## Files

```text
lab2_chat_assistant.ipynb   the full lab: key loading, single-turn, multi-turn, memory, errors, tests
chat_cli.py                 the same assistant as a terminal chat, for the live demo
outputs/                    saved conversations and test results (JSON)
screenshots/                output screenshots
```
