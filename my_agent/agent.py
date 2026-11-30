"""Your campus helper agent.

Run from the agent-day1 folder:  adk run my_agent   (or: adk web)
"""
import os

from google.adk.agents import Agent

# TODO(step 2): from campus_tools import get_bus_timings
# TODO(step 3): also import get_events from campus_tools

MODEL = os.environ.get("CTF_MODEL", "gemini-2.5-flash")


root_agent = Agent(
    name="campus_helper",
    model=MODEL,
    instruction=(
        "You help CVR students with campus questions. Use your tools for facts "
        "instead of guessing. If a tool returns an error, explain it simply."
    ),
    tools=[
        # TODO(step 2): add get_bus_timings
        # TODO(step 3): add get_events
        # TODO(step 4): write a tool of your own above root_agent and add it here
    ],
)
