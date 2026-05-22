"""Credit budget tracking for a single run.

MiMo Token Plan tiers (monthly):
    Lite     —     60M Credits — ¥39
    Standard —    200M Credits — ¥99
    Pro      —    700M Credits — ¥329
    Max      —  1,600M Credits — ¥659

Even on Max tier (1.6B Credits/month) a runaway agent loop can burn through a
day's worth of budget in minutes, so every Client charges a tracker by default.
"""
from __future__ import annotations

import os
import time
from dataclasses import dataclass, field


class BudgetExceeded(RuntimeError):
    """Raised when a charge would push the run over its credit budget."""


@dataclass
class BudgetTracker:
    limit: int | None = None  # None = no limit
    spent: int = 0
    started_at: float = field(default_factory=time.time)
    by_model: dict[str, int] = field(default_factory=dict)

    @classmethod
    def from_env(cls) -> "BudgetTracker":
        raw = os.environ.get("MIMO_RUN_BUDGET_CREDITS")
        limit = int(raw) if raw and raw.strip() else None
        return cls(limit=limit)

    def charge(self, credits: int, *, model: str = "unknown") -> None:
        if self.limit is not None and self.spent + credits > self.limit:
            raise BudgetExceeded(
                f"run budget {self.limit:,} credits exceeded "
                f"({self.spent:,} already spent, {credits:,} requested)"
            )
        self.spent += credits
        self.by_model[model] = self.by_model.get(model, 0) + credits

    @property
    def elapsed(self) -> float:
        return time.time() - self.started_at

    def summary(self) -> dict[str, object]:
        return {
            "spent_credits": self.spent,
            "limit": self.limit,
            "elapsed_seconds": round(self.elapsed, 2),
            "by_model": dict(self.by_model),
        }
