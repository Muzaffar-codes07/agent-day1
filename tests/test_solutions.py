"""Every saved step must load and be wired correctly. No test here touches the network."""
import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class FakeModels:
    def __init__(self):
        self.calls = []

    def generate_content(self, model, contents):
        self.calls.append((model, contents))
        return type("Reply", (), {"text": "An agent acts."})()


def test_step1_solution_calls_model_with_prompt(monkeypatch):
    mod = load(ROOT / "solutions/step1/step1_call_model.py", "sol_step1")
    models = FakeModels()
    monkeypatch.setattr(mod.genai, "Client", lambda: type("C", (), {"models": models})())
    assert mod.ask("hi") == "An agent acts."
    assert models.calls == [(mod.MODEL, "hi")]


@pytest.mark.parametrize("step, tools", [
    (2, ["get_bus_timings"]),
    (3, ["get_bus_timings", "get_events"]),
    (4, ["get_bus_timings", "get_events", "get_canteen_menu"]),
])
def test_solution_agents_have_expected_tools(step, tools):
    mod = load(ROOT / f"solutions/step{step}/my_agent/agent.py", f"sol_step{step}")
    assert mod.root_agent.name == "campus_helper"
    assert [t.__name__ for t in mod.root_agent.tools] == tools


def test_step4_own_tool_works():
    mod = load(ROOT / "solutions/step4/my_agent/agent.py", "sol_step4_tool")
    assert mod.get_canteen_menu("monday")["day"] == "Monday"
    assert "error" in mod.get_canteen_menu("someday")


def test_starter_agent_loads_with_no_tools_yet():
    mod = load(ROOT / "my_agent/agent.py", "starter_agent")
    assert mod.root_agent.name == "campus_helper" and mod.root_agent.tools == []


def test_starter_files_have_todo_markers():
    for f in ("step1_call_model.py", "my_agent/agent.py"):
        assert "TODO(step" in (ROOT / f).read_text(encoding="utf-8")


def test_saved_agents_are_runnable_packages():
    for step in (2, 3, 4):
        init = ROOT / f"solutions/step{step}/my_agent/__init__.py"
        assert "from . import agent" in init.read_text(encoding="utf-8")
