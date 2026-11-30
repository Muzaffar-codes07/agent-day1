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
    # TODO(step 1): call client.models.generate_content(model=MODEL, contents=prompt)
    #               and return the reply's .text
    raise NotImplementedError("Fill in TODO(step 1) in step1_call_model.py")


if __name__ == "__main__":
    print(ask("In one sentence, what is an AI agent?"))
