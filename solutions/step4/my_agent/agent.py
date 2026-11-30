"""Your campus helper agent.

Run from the agent-day1 folder:  adk run my_agent   (or: adk web)
"""
import os

from google.adk.agents import Agent

from campus_tools import get_bus_timings, get_events

MODEL = os.environ.get("CTF_MODEL", "gemini-2.5-flash")


CANTEEN_MENU = {
    "Monday": ["Idli", "Veg biryani", "Curd rice"],
    "Tuesday": ["Poori", "Chapati with dal", "Lemon rice"],
    "Wednesday": ["Dosa", "Fried rice", "Sambar rice"],
    "Thursday": ["Upma", "Veg pulao", "Curd rice"],
    "Friday": ["Pongal", "Chole bhature", "Tomato rice"],
}


def get_canteen_menu(day: str) -> dict:
    """Get the college canteen menu for a weekday.

    Args:
        day: a weekday name like "Monday".

    Returns:
        {"day": ..., "items": [...]} or {"error": ...}.
    """
    name = day.strip().capitalize()
    if name not in CANTEEN_MENU:
        return {"error": f"The canteen is open {', '.join(CANTEEN_MENU)}"}
    return {"day": name, "items": CANTEEN_MENU[name]}


root_agent = Agent(
    name="campus_helper",
    model=MODEL,
    instruction=(
        "You help CVR students with campus questions. Use your tools for facts "
        "instead of guessing. If a tool returns an error, explain it simply."
    ),
    tools=[get_bus_timings, get_events, get_canteen_menu],
)
