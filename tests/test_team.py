import pytest

import app as entry
from agents import team
from agents.tools import CONTROL_CHECKLISTS, monthly_cost_math


@pytest.fixture(autouse=True)
def region(monkeypatch):
    monkeypatch.setenv("AWS_DEFAULT_REGION", "us-east-1")


def test_monthly_cost_math():
    assert monthly_cost_math(0.1, 2, 10) == {"monthly_usd": 156.0, "annual_usd": 1872.0}
    with pytest.raises(ValueError):
        monthly_cost_math(-1)


def test_checklists_have_aws_mappings():
    for items in CONTROL_CHECKLISTS.values():
        assert all({"id", "name", "aws"} <= set(i) for i in items)


def test_supervisor_exposes_each_specialist_as_tool():
    supervisor = team.build_supervisor()
    assert set(supervisor.tool_names) == {s.tool_name for s in team.SPECIALISTS}


def test_specialist_tool_runs_agent_with_its_prompt(monkeypatch):
    seen = {}

    class FakeAgent:
        def __init__(self, **kwargs):
            seen.update(kwargs)

        def __call__(self, request):
            return f"design for: {request}"

    monkeypatch.setattr(team, "Agent", FakeAgent)
    spec = team.SPECIALISTS[1]
    wrapped = team.specialist_as_tool(spec, model_factory=lambda: "model")
    out = wrapped(request="3-tier app")
    assert out == "design for: 3-tier app"
    assert seen["system_prompt"] == spec.system_prompt
    assert seen["name"] == "cost_analyst"


@pytest.mark.parametrize("payload", [{}, {"prompt": "  "}, {"prompt": 5}, {"prompt": "x" * 9000}])
def test_entrypoint_rejects_bad_payloads(payload):
    assert "error" in entry.invoke(payload)


def test_entrypoint_returns_result(monkeypatch):
    monkeypatch.setattr(entry, "_supervisor", lambda prompt: f"ok: {prompt}")
    assert entry.invoke({"prompt": "Design a data lake"}) == {"result": "ok: Design a data lake"}
