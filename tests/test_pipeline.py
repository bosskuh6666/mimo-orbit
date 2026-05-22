"""Tests run without hitting the network. The Client is mocked."""
from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from mimo_orbit import Pipeline
from mimo_orbit.agents import AgentRole
from mimo_orbit.budget import BudgetTracker, BudgetExceeded
from mimo_orbit.client import Client, ClientConfig
from mimo_orbit.pipeline import Step


def _fake_client(text: str = "ok") -> Client:
    cfg = ClientConfig(api_key="sk-test", default_model="MiMo-V2.5-Pro",
                       light_model="MiMo-V2.5")
    c = Client.__new__(Client)
    c.config = cfg
    c.tracker = BudgetTracker()
    inner = MagicMock()
    resp = MagicMock()
    resp.choices = [MagicMock(message=MagicMock(content=text))]
    resp.model = cfg.default_model
    resp.usage = MagicMock(prompt_tokens=10, completion_tokens=5)
    inner.chat.completions.create.return_value = resp
    c._client = inner
    return c


def test_credit_ratio_pro_is_2x():
    c = _fake_client("hello")
    out = c.chat([{"role": "user", "content": "hi"}])
    assert out["credits"] == (10 + 5) * 2  # Pro tier doubles


def test_credit_ratio_light_is_1x():
    c = _fake_client("hello")
    c.config.default_model = "MiMo-V2.5"
    out = c.chat([{"role": "user", "content": "hi"}])
    assert out["credits"] == 10 + 5


def test_budget_blocks_overspend():
    c = _fake_client("hello")
    c.tracker = BudgetTracker(limit=10)
    with pytest.raises(BudgetExceeded):
        c.chat([{"role": "user", "content": "hi"}])  # would charge 30


def test_pipeline_threads_steps():
    c = _fake_client("step output")
    p = Pipeline(client=c)
    result = p.run(
        goal="trivial",
        steps=[
            Step(role=AgentRole.PLANNER, instruction="plan"),
            Step(role=AgentRole.CODER, instruction="code"),
        ],
    )
    assert len(result.transcript) == 2
    assert result.final_output == "step output"
    assert result.total_credits > 0
