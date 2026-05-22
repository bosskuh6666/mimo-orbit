"""Single-role agents.

Roles are dataclasses. Behavior is defined declaratively (system prompt,
preferred model, temperature) so a Pipeline can wire them together without
touching API plumbing.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from .client import Client


class AgentRole(str, Enum):
    PLANNER = "planner"
    RESEARCHER = "researcher"
    CODER = "coder"
    REVIEWER = "reviewer"
    SUMMARIZER = "summarizer"


# Default behaviors per role. Tuned for MiMo V2.5 series.
ROLE_DEFAULTS: dict[AgentRole, dict[str, Any]] = {
    AgentRole.PLANNER: {
        "system": (
            "You are a senior planning agent. Decompose the user's goal into "
            "ordered, atomic steps. Each step has a single owner role: "
            "researcher, coder, reviewer, or summarizer. Output JSON: "
            "[{step, owner, instruction}]. No prose."
        ),
        "temperature": 0.0,
        "use_light_model": True,
    },
    AgentRole.RESEARCHER: {
        "system": (
            "You are a research agent. Given a question, return a structured "
            "answer with sources/links if any, assumptions stated explicitly, "
            "and unknowns flagged. Be terse."
        ),
        "temperature": 0.2,
        "use_light_model": True,
    },
    AgentRole.CODER: {
        "system": (
            "You are a senior implementation agent using MiMo-V2.5-Pro. "
            "Write production-ready code. Prefer the project's existing "
            "conventions. Output the file path and full file content in a "
            "single fenced block per file."
        ),
        "temperature": 0.1,
        "use_light_model": False,
    },
    AgentRole.REVIEWER: {
        "system": (
            "You are a code review agent. For each proposed change report "
            "correctness issues, security risks, perf hotspots, and a verdict: "
            "APPROVE, REQUEST_CHANGES, or BLOCK. Be concrete, cite line refs."
        ),
        "temperature": 0.0,
        "use_light_model": False,
    },
    AgentRole.SUMMARIZER: {
        "system": (
            "You are a summarization agent. Given a transcript or artifact, "
            "produce a tight executive summary (<=8 bullets). No filler."
        ),
        "temperature": 0.2,
        "use_light_model": True,
    },
}


@dataclass
class Agent:
    role: AgentRole
    client: Client
    name: str | None = None
    system_override: str | None = None
    extra_messages: list[dict[str, str]] = field(default_factory=list)

    @property
    def system_prompt(self) -> str:
        return self.system_override or ROLE_DEFAULTS[self.role]["system"]

    def run(self, user_prompt: str, *, history: list[dict[str, str]] | None = None,
            **kwargs: Any) -> dict[str, Any]:
        defaults = ROLE_DEFAULTS[self.role]
        messages: list[dict[str, str]] = [{"role": "system", "content": self.system_prompt}]
        messages.extend(self.extra_messages)
        if history:
            messages.extend(history)
        messages.append({"role": "user", "content": user_prompt})

        kwargs.setdefault("temperature", defaults["temperature"])
        if defaults["use_light_model"]:
            return self.client.light_chat(messages, **kwargs)
        return self.client.chat(messages, **kwargs)
