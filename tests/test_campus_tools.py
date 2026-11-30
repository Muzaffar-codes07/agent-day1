from campus_tools import get_bus_timings, get_events


def test_bus_timings_next_three_after_time():
    r = get_bus_timings("Route 1 - LB Nagar", after="07:00")
    assert r["route"] == "Route 1 - LB Nagar"
    assert r["departures"] == ["07:10", "07:40", "08:15"]


def test_bus_timings_defaults_to_first_three_of_the_day():
    assert get_bus_timings("Route 1 - LB Nagar")["departures"] == ["06:30", "07:10", "07:40"]


def test_bus_timings_none_left_today():
    assert get_bus_timings("Route 1 - LB Nagar", after="23:00")["departures"] == []


def test_bus_timings_unknown_route_lists_routes():
    r = get_bus_timings("Route 99")
    assert r["error"].startswith("No route named Route 99. Routes: ")
    assert "Route 1 - LB Nagar" in r["error"]


def test_bus_timings_case_insensitive_route():
    assert get_bus_timings("route 1 - lb nagar")["route"] == "Route 1 - LB Nagar"


def test_bus_timings_bad_time_message():
    assert get_bus_timings("Route 1 - LB Nagar", after="7am") == {
        "error": "Use a 24-hour time like 07:30"}


def test_events_for_date():
    r = get_events("2026-12-22")
    assert r["date"] == "2026-12-22"
    assert any("Agentic CTF" in e["title"] for e in r["events"])


def test_events_empty_day():
    assert get_events("2026-12-25") == {"date": "2026-12-25", "events": []}


def test_events_bad_date_message():
    assert get_events("22/12/2026") == {"error": "Use a date like 2026-12-22"}


def test_tools_have_docstrings():
    assert get_bus_timings.__doc__ and get_events.__doc__
