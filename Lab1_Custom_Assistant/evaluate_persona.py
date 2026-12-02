"""Run the Lab 1 test prompts against one version of PyMentor's instructions.

I test the assistant by hand in Google AI Studio (screenshots), but by hand it is
hard to make a fair before/after comparison. This script sends the same six test
prompts with the same model and settings, once per instruction version, and saves
every answer to results/<version>_outputs.md so I can score them with the rubric.

Usage (from this folder):
    python evaluate_persona.py v1
    python evaluate_persona.py v2
"""
import argparse
import json
import os
import time
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI, APIError, APIConnectionError, InternalServerError, RateLimitError

# Gemini's OpenAI-compatible endpoint: same openai library, free Gemini model.
BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
MODEL = "gemini-3.5-flash-lite"

HERE = Path(__file__).resolve().parent


def make_client():
    """Read the key from .env (repo root) or the environment. The key is never written in code."""
    load_dotenv(HERE.parent / ".env")
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise SystemExit("GEMINI_API_KEY not found. Create a .env file with the line GEMINI_API_KEY=your_key.")
    # max_retries=0 turns off the library's own silent retries, so every retry happens (and is printed) below.
    return OpenAI(api_key=api_key, base_url=BASE_URL, max_retries=0)


def ask(client, system_prompt, user_prompt, retries=3):
    """One single-turn call. Every test prompt starts a fresh chat, so tests do not affect each other."""
    for attempt in range(1, retries + 1):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                timeout=60,
            )
            return response.choices[0].message.content or "[empty response]"
        except (RateLimitError, InternalServerError, APIConnectionError) as e:
            # Temporary problems: 429 (too many requests), 5xx such as 503 (model overloaded), network.
            wait = 20 * attempt
            print(f"  {type(e).__name__}, waiting {wait} s (attempt {attempt} of {retries})")
            time.sleep(wait)
        except APIError as e:
            return f"[API error: {e}]"
    return f"[gave up after {retries} attempts]"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("version", help="instruction version, for example v1 or v2")
    args = parser.parse_args()

    system_prompt = (HERE / "persona" / f"instructions_{args.version}.txt").read_text(encoding="utf-8")
    tests = json.loads((HERE / "test_prompts.json").read_text(encoding="utf-8"))
    client = make_client()

    lines = [
        f"# PyMentor test run: instructions {args.version}",
        "",
        f"Model: `{MODEL}`. Run on {datetime.now():%Y-%m-%d %H:%M}. "
        f"Instructions: `persona/instructions_{args.version}.txt`. "
        "Each prompt is a fresh single-turn chat. Responses are copied exactly as the model returned them.",
        "",
    ]
    for test in tests:
        print(f"{test['id']}: {test['category']}")
        answer = ask(client, system_prompt, test["prompt"])
        lines += [
            f"## {test['id']}: {test['category']}",
            "",
            "**Prompt**",
            "",
            "```text",
            test["prompt"],
            "```",
            "",
            f"**What a good answer does:** {test['good_answer']}",
            "",
            "**Response**",
            "",
            answer.strip(),
            "",
            "---",
            "",
        ]
        time.sleep(5)  # stay under the free tier requests-per-minute limit

    out = HERE / "results" / f"{args.version}_outputs.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
