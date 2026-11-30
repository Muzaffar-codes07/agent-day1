"""Campus tools your agent can call.

The model reads each function's docstring to decide when to use it, so keep the
docstrings clear. Tools return a dict and never raise: errors come back as {"error": ...}
so the model can explain them.
"""
import json
import re
from datetime import date
from pathlib import Path

DATA = Path(__file__).parent / "campus_data"
_TIME = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


def _load(name: str) -> dict:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def get_bus_timings(route: str, after: str = "00:00") -> dict:
    """Get the next college bus departures on a route.

    Args:
        route: the route name, for example "Route 1 - LB Nagar".
        after: a 24-hour time like "07:30"; only departures at or after it are returned.

    Returns:
        {"route": ..., "departures": [up to 3 times]} or {"error": ...}.
    """
    if not _TIME.match(after):
        return {"error": "Use a 24-hour time like 07:30"}
    routes = _load("bus_timings.json")["routes"]
    match = next((name for name in routes if name.lower() == route.strip().lower()), None)
    if match is None:
        return {"error": f"No route named {route}. Routes: {', '.join(routes)}"}
    return {"route": match, "departures": [t for t in routes[match] if t >= after][:3]}


def get_events(date_text: str) -> dict:
    """Get the department events on one day.

    Args:
        date_text: a date like "2026-12-22".

    Returns:
        {"date": ..., "events": [{"time", "title", "place"}, ...]} or {"error": ...}.
    """
    try:
        day = date.fromisoformat(date_text.strip()).isoformat()
    except ValueError:
        return {"error": "Use a date like 2026-12-22"}
    events = [
        {k: e[k] for k in ("time", "title", "place")}
        for e in _load("calendar.json")["events"]
        if e["date"] == day
    ]
    return {"date": day, "events": events}
