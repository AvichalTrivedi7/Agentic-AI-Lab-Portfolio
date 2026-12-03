"""LCA Unit 1: run the same student request with three prompting techniques.

Zero-shot, role-based and structured prompts go to the same model with the same
settings, so the only thing that changes is the prompt. Every answer is printed
and saved to outputs/prompt_outputs.md.
"""

import os
import time
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

MODEL = "gemini-3.5-flash-lite"
BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
HERE = Path(__file__).parent

STUDENT_REQUEST = """I am a first-year B.Sc. student. My code gives an error:

total = 45 + 30
print("Total marks: " + total)

TypeError: can only concatenate str (not "int") to str

Also, my Python test is in 5 days and I am weak in loops and lists. Help me."""

ROLE = (
    "You are PyMentor, a patient Python tutor for first-year B.Sc. Data Science students. "
    "You explain errors in simple words, give hints instead of complete corrected code, "
    "and keep your answers short and encouraging."
)

STRUCTURE = """

Answer in exactly this format:
1. Error: what the error means, in one or two sentences.
2. Cause: the exact line and value that cause it.
3. Hint: how to fix it, without writing the corrected line.
4. 5-day plan: a table with columns Day, Topic, Practice task (only loops and lists).
5. Check yourself: one short practice question on loops.
Keep the whole answer under 250 words."""

PROMPTS = [
    ("Prompt 1: Zero-shot", [
        {"role": "user", "content": STUDENT_REQUEST},
    ]),
    ("Prompt 2: Role-based", [
        {"role": "system", "content": ROLE},
        {"role": "user", "content": STUDENT_REQUEST},
    ]),
    ("Prompt 3: Structured", [
        {"role": "user", "content": STUDENT_REQUEST + STRUCTURE},
    ]),
]


def main():
    load_dotenv(HERE.parent / ".env")
    client = OpenAI(api_key=os.getenv("GEMINI_API_KEY"), base_url=BASE_URL)

    lines = [f"# LCA Unit 1 prompt outputs\n\nModel: `{MODEL}`, default settings. "
             f"Run on {datetime.now():%Y-%m-%d %H:%M}.\n"]
    for title, messages in PROMPTS:
        response = client.chat.completions.create(model=MODEL, messages=messages)
        answer = response.choices[0].message.content
        print("=" * 70)
        print(title)
        print("=" * 70)
        print(answer)
        print()
        lines.append(f"\n## {title}\n\n**Messages sent**\n")
        for m in messages:
            lines.append(f"\n[{m['role']}]\n```text\n{m['content']}\n```\n")
        lines.append(f"\n**Response**\n\n{answer}\n")
        time.sleep(5)  # stay under the free tier requests-per-minute limit

    (HERE / "outputs" / "prompt_outputs.md").write_text("".join(lines), encoding="utf-8")
    print("Saved outputs/prompt_outputs.md")


if __name__ == "__main__":
    main()
