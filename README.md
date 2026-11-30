# Agentic CTF: Day 1 starter

You'll build a small AI agent that answers campus questions with tools, then learn how attackers break agents like it. The full setup guide is on the [event site](https://muzaffar-codes07.github.io/agentic-ctf-site/setup.html).

## 1. Set up (before Day 1)

1. Install **Python 3.11 or newer** and **VS Code**.
2. Create a Gemini API key at https://aistudio.google.com with a **personal Gmail**. College Google accounts often have AI Studio turned off.
3. Get this folder: `git clone https://github.com/Muzaffar-codes07/agent-day1`, or use *Code → Download ZIP*. Then open a terminal inside it.
4. Copy `.env.example` to `.env` and paste your key after `GOOGLE_API_KEY=`. Never share or commit `.env`.
5. Run the setup check (section 3). It also creates `.venv`, the folder's own Python with everything installed.

## 2. Build steps (on Day 1)

Each step has blanks marked `# TODO(step N)`. Run everything through the folder's own Python:

| Step | You write | Windows | macOS / Linux |
|---|---|---|---|
| 1 | One model call in `step1_call_model.py` | `.venv\Scripts\python step1_call_model.py` | `.venv/bin/python step1_call_model.py` |
| 2 | Add the bus timings tool to `my_agent/agent.py` | `.venv\Scripts\python -m google.adk.cli run my_agent` | `.venv/bin/python -m google.adk.cli run my_agent` |
| 3 | Add the calendar tool | `.venv\Scripts\python -m google.adk.cli web` | `.venv/bin/python -m google.adk.cli web` |
| 4 | Write a tool of your own and add it | same as step 3 | same as step 3 |

`web` opens a chat page in your browser at http://localhost:8000. Try questions like *"When is the next Route 1 bus after 7:30?"* or *"What's on 22 December?"*

**Fell behind? Switch to a saved step.** This replaces your `my_agent` folder:

| | Windows (PowerShell) | macOS / Linux |
|---|---|---|
| Step 1 | `Copy-Item solutions\step1\step1_call_model.py .` | `cp solutions/step1/step1_call_model.py .` |
| Steps 2–4 | `Copy-Item -Recurse -Force solutions\step3\my_agent .` | `rm -rf my_agent && cp -r solutions/step3/my_agent .` |

(Change `step3` to the step you want.)

## 3. Setup check

Your **setup code** is on your Team page on the event platform. From inside this folder:

- **Windows:** `powershell -ExecutionPolicy Bypass -File .\check.ps1 24B81A05MA K7Q2XM`
- **macOS / Linux:** `./check.sh 24B81A05MA K7Q2XM`

The first run creates `.venv` and installs packages, which takes a few minutes. You should see four `[PASS]` lines and `Setup verified`. Your API key never leaves your laptop.

| You see | Fix |
|---|---|
| `Python 3.11 or newer not found` / `[FAIL] Python` | Install Python 3.11+ from python.org, tick *Add python.exe to PATH*, open a new terminal |
| `[FAIL] Gemini API key` | Copy `.env.example` to `.env` and paste your AI Studio key |
| `key rejected` | Create a new key in AI Studio with a **personal** Gmail |
| `quota hit` | Wait a minute and run again |
| `model not available` | Update this folder (`git pull`, or download the ZIP again) and run again |
| `no internet` / `unexpected reply` | Check your connection; if the Wi-Fi has a login page, sign in first |
| `Roll number or setup code is wrong` | Copy both again from your Team page |
| `Platform not live yet` | Your laptop is ready. Once registration opens, update this folder and run again |

## What's in here

- `campus_tools.py`: the tools (bus timings, events). The model reads each docstring to decide when to call a tool.
- `campus_data/`: made-up practice data.
- `my_agent/`: your agent, with blanks to fill.
- `solutions/`: the saved version of every step.
