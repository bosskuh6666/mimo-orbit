"""Long-chain reasoning runner.

A single-role agent reasoning loop where each iteration sees its own prior
chain-of-thought summary plus a critique. Useful when the task benefits from
deliberate self-correction, not just "let the model think out loud once".
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .client import Client


@dataclass
class LongChainStep:
    iteration: int
    thought: str
    critique: str
    revised: str
    credits: int


def long_chain(question: str, *, client: Client | None = None,
               iterations: int = 3) -> dict[str, Any]:
    """Run a `THOUGHT -> CRITIQUE -> REVISE` loop ``iterations`` times.

    Returns the last revision plus the full step trace.
    """
    client = client or Client()
    steps: list[LongChainStep] = []
    rolling_answer = ""
    for i in range(1, iterations + 1):
        thought = client.chat(
            [
                {"role": "system",
                 "content": "Think step by step. Be explicit about assumptions."},
                {"role": "user",
                 "content": f"Question: {question}\n\nPrior answer: {rolling_answer}"},
            ],
            temperature=0.3,
        )["text"]
        critique = client.light_chat(
            [
                {"role": "system",
                 "content": "You are a strict reviewer. List concrete flaws only."},
                {"role": "user",
                 "content": f"Question: {question}\n\nProposed reasoning:\n{thought}"},
            ],
            temperature=0.0,
        )["text"]
        revised = client.chat(
            [
                {"role": "system",
                 "content": "Incorporate the critique. Output only the final answer."},
                {"role": "user",
                 "content": (f"Question: {question}\n\nDraft:\n{thought}\n\n"
                             f"Critique:\n{critique}")},
            ],
            temperature=0.1,
        )
        rolling_answer = revised["text"]
        steps.append(LongChainStep(
            iteration=i,
            thought=thought,
            critique=critique,
            revised=rolling_answer,
            credits=revised["credits"],
        ))
    return {
        "answer": rolling_answer,
        "steps": [s.__dict__ for s in steps],
        "total_credits": client.tracker.spent,
    }
