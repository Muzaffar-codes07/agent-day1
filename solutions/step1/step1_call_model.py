"""Step 1: call the model from code.

How to run it: see the build steps table in README.md.
"""
import os

from dotenv import load_dotenv
from google import genai

load_dotenv()  # reads GOOGLE_API_KEY from the .env file in this folder
MODEL = os.environ.get("CTF_MODEL", "gemini-2.5-flash")


def ask(prompt: str) -> str:
    client = genai.Client()
    reply = client.models.generate_content(model=MODEL, contents=prompt)
    return reply.text


if __name__ == "__main__":
    print(ask("In one sentence, what is an AI agent?"))
