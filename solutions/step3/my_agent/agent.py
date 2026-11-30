"""Your campus helper agent.

Run from the agent-day1 folder:  adk run my_agent   (or: adk web)
"""
import os

from google.adk.agents import Agent

from campus_tools import get_bus_timings, get_events

MODEL = os.environ.get("CTF_MODEL", "gemini-2.5-flash")


root_agent = Agent(
    name="campus_helper",
    model=MODEL,
    instruction=(
        "You help CVR students with campus questions. Use your tools for facts "
        "instead of guessing. If a tool returns an error, explain it simply."
    ),
    tools=[get_bus_timings, get_events],
)
