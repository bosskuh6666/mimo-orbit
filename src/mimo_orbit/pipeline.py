"""Sequential multi-agent pipeline.

The pipeline composes role-specialized agents and threads each step's output
into the next step's prompt. It is intentionally synchronous and small:
larger orchestration (DAGs, retries, branching) belongs in a downstream
framework like Hermes Agent or LangGraph that imports this package.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Callable

from .agents import Agent, AgentRole
from .client import Client


@dataclass
class Step:
    role: AgentRole
    instruction: str
    transform: Callable[[str, dict[str, Any]], str] | None = None


@dataclass
class PipelineResult:
    final_output: str
    transcript: list[dict[str, Any]] = field(default_factory=list)
    total_credits: int = 0

    def to_json(self) -> str:
        return json.dumps(
            {
                "final_output": self.final_output,
                "total_credits": self.total_credits,
                "steps": self.transcript,
            },
            indent=2,
        )


class Pipeline:
    """Compose Agents into a linear plan->...->summarize chain."""

    def __init__(self, client: Client | None = None) -> None:
        self.client = client or Client()
        self._agents: dict[AgentRole, Agent] = {}

    def agent(self, role: AgentRole) -> Agent:
        if role not in self._agents:
            self._agents[role] = Agent(role=role, client=self.client)
        return self._agents[role]

    def run(self, goal: str, steps: list[Step]) -> PipelineResult:
        transcript: list[dict[str, Any]] = []
        prior = goal
        for i, step in enumerate(steps, start=1):
            agent = self.agent(step.role)
            user_prompt = (
                f"## Goal\n{goal}\n\n"
                f"## Prior output\n{prior}\n\n"
                f"## Your task ({step.role.value})\n{step.instruction}"
            )
            result = agent.run(user_prompt)
            text = result["text"]
            if step.transform:
                text = step.transform(text, result)
            transcript.append({
                "i": i,
                "role": step.role.value,
                "instruction": step.instruction,
                "model": result["model"],
                "credits": result["credits"],
                "output": text,
            })
            prior = text
        return PipelineResult(
            final_output=prior,
            transcript=transcript,
            total_credits=self.client.tracker.spent,
        )
