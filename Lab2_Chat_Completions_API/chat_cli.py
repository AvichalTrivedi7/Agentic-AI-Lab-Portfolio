"""PyMentor in the terminal: a multi-turn chat with memory (Lab 2, demo version).

Same logic as the notebook, in one file, for a live demo:
    python chat_cli.py
Commands while chatting: 'reset' clears the memory, 'save' writes the chat to
outputs/cli_chat.json, 'quit' exits.
"""
import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import (OpenAI, APIError, APIConnectionError, AuthenticationError,
                    BadRequestError, InternalServerError, RateLimitError)

BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
MODEL = "gemini-3.5-flash-lite"
MAX_TURNS = 10
MAX_INPUT_CHARS = 4000

HERE = Path(__file__).resolve().parent
# Same instructions as Lab 1, read from one file so the two labs never drift apart.
SYSTEM_PROMPT = (HERE.parent / "Lab1_Custom_Assistant" / "persona" / "instructions_v4.txt").read_text(encoding="utf-8")


def make_client():
    """The key comes from .env in the repository root (or an environment variable), never from the code."""
    load_dotenv(HERE.parent / ".env")
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise SystemExit("GEMINI_API_KEY not found. Create a .env file with the line GEMINI_API_KEY=your_key.")
    # max_retries=0: no silent retries inside the library; call_model does the retrying.
    return OpenAI(api_key=key, base_url=BASE_URL, max_retries=0)


def error_detail(e):
    """Get the readable reason out of an API error. Gemini wraps the error in a list, OpenAI does not."""
    body = e.body[0] if isinstance(e.body, list) and e.body else e.body
    if isinstance(body, dict):
        body = body.get("error", body)
        if isinstance(body, dict) and "message" in body:
            return body["message"]
    return e.message


def call_model(client, messages, retries=3):
    """Return the reply text, or None after printing what went wrong."""
    for attempt in range(1, retries + 1):
        try:
            response = client.chat.completions.create(model=MODEL, messages=messages, timeout=60)
            return response.choices[0].message.content or ""
        except (AuthenticationError, BadRequestError) as e:
            print(f"[Error {e.status_code}] Request rejected: {error_detail(e)}")
            return None  # a bad key or bad request will not fix itself, so no retry
        except (RateLimitError, InternalServerError, APIConnectionError) as e:
            if attempt == retries:
                print(f"[Error] {type(e).__name__}, gave up after {retries} attempts.")
                return None
            wait = 5 * 2 ** (attempt - 1)
            print(f"[Retry] {type(e).__name__}, waiting {wait} s")
            time.sleep(wait)
        except APIError as e:
            print(f"[Error] {type(e).__name__}: {error_detail(e)}")
            return None


def main():
    client = make_client()
    system_message = {"role": "system", "content": SYSTEM_PROMPT}
    history = []  # the memory: past user and assistant messages

    print(f"PyMentor ({MODEL}). Commands: reset, save, quit.")
    while True:
        try:
            user_text = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break

        if user_text.lower() in {"quit", "exit"}:
            print("Bye!")
            break
        if user_text.lower() == "reset":
            history = []
            print("(memory cleared)")
            continue
        if user_text.lower() == "save":
            out = HERE / "outputs" / "cli_chat.json"
            out.parent.mkdir(exist_ok=True)
            out.write_text(json.dumps(history, indent=2, ensure_ascii=False), encoding="utf-8")
            print(f"(saved {len(history)} messages to {out.name})")
            continue
        if not user_text:
            continue
        if len(user_text) > MAX_INPUT_CHARS:
            print(f"(too long: {len(user_text)} characters, limit {MAX_INPUT_CHARS})")
            continue

        new_message = {"role": "user", "content": user_text}
        recent = history[-2 * MAX_TURNS:]  # last MAX_TURNS complete exchanges
        reply = call_model(client, [system_message] + recent + [new_message])
        if reply is None:
            continue  # nothing stored: a question with no answer is not remembered
        history += [new_message, {"role": "assistant", "content": reply}]
        print(f"\nPyMentor: {reply}")


if __name__ == "__main__":
    main()
