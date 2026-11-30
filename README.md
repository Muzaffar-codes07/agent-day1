# Agentic CTF: Day 1 starter

You'll build a small AI agent that answers campus questions with tools, then learn how attackers break agents like it. The full setup guide is on the event site.

## 1. Set up (before Day 1)

1. Install **Python 3.10 or newer** and **VS Code**.
2. Create a Gemini API key at https://aistudio.google.com with a **personal Gmail**. College Google accounts often have AI Studio turned off.
3. Get this folder:
   ```
   git clone https://github.com/Muzaffar-codes07/agent-day1
   cd agent-day1
   ```
4. Copy `.env.example` to `.env` and paste your key after `GOOGLE_API_KEY=`. Never share or commit `.env`.
5. Run the setup check (see section 3).

## 2. Build steps (on Day 1)

Each step has blanks marked `# TODO(step N)`. If you fall behind, copy the saved version of that step and carry on.

| Step | You write | Run it with |
|---|---|---|
| 1 | One model call in `step1_call_model.py` | `python step1_call_model.py` |
| 2 | Add the bus timings tool to `my_agent/agent.py` | `adk run my_agent` |
| 3 | Add the calendar tool | `adk run my_agent` or `adk web` |
| 4 | Write a tool of your own and add it | `adk web` |

Try questions like *"When is the next Route 1 bus after 7:30?"* or *"What's on 22 December?"*

**Switch to a saved step.** This replaces your `my_agent` folder:

| | Windows (PowerShell) | macOS / Linux |
|---|---|---|
| Step 1 | `Copy-Item solutions\step1\step1_call_model.py .` | `cp solutions/step1/step1_call_model.py .` |
| Steps 2–4 | `Copy-Item -Recurse -Force solutions\step3\my_agent .` | `rm -rf my_agent && cp -r solutions/step3/my_agent .` |

(Change `step3` to the step you want.)

## What's in here

- `campus_tools.py`: the tools (bus timings, events). The model reads each docstring to decide when to call a tool.
- `campus_data/`: made-up practice data.
- `my_agent/`: your agent, with blanks to fill.
- `solutions/`: the saved version of every step.
