"""Thin wrapper over MiMo's OpenAI-compatible API.

MiMo exposes both an OpenAI-compatible endpoint and an Anthropic-compatible
endpoint. We use the OpenAI shape because it is the most widely supported by
agent frameworks (Hermes Agent, Aider, Cline, OpenCode, ...).
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Any

from openai import OpenAI

from .budget import BudgetTracker


@dataclass
class ClientConfig:
    """Loadable from env via :meth:`from_env`."""

    api_key: str
    base_url: str = "https://api.xiaomimimo.com/v1"
    default_model: str = "MiMo-V2.5-Pro"
    light_model: str = "MiMo-V2.5"
    timeout: float = 120.0
    extra_headers: dict[str, str] = field(default_factory=dict)

    @classmethod
    def from_env(cls) -> "ClientConfig":
        api_key = os.environ.get("MIMO_API_KEY")
        if not api_key:
            raise RuntimeError(
                "MIMO_API_KEY is not set. Get one at https://platform.xiaomimimo.com "
                "and export it (or copy .env.example to .env)."
            )
        return cls(
            api_key=api_key,
            base_url=os.environ.get("MIMO_BASE_URL", cls.base_url),
            default_model=os.environ.get("MIMO_MODEL", cls.default_model),
            light_model=os.environ.get("MIMO_MODEL_LIGHT", cls.light_model),
        )


class Client:
    """Synchronous chat completion wrapper.

    Async support is intentionally omitted to keep the dependency surface
    small. For high-throughput batch work prefer :mod:`asyncio` + ``httpx``.
    """

    # MiMo Token Plan credit accounting. Pro models bill 2 credits / token,
    # regular V2.5 bills 1 credit / token. TTS is currently free during the
    # MiMo Orbit campaign. Source: platform.xiaomimimo.com/docs.
    PRO_CREDIT_RATIO = 2
    STD_CREDIT_RATIO = 1

    def __init__(self, config: ClientConfig | None = None,
                 tracker: BudgetTracker | None = None) -> None:
        self.config = config or ClientConfig.from_env()
        self.tracker = tracker or BudgetTracker.from_env()
        self._client = OpenAI(
            api_key=self.config.api_key,
            base_url=self.config.base_url,
            timeout=self.config.timeout,
            default_headers=self.config.extra_headers or None,
        )

    # ------------------------------------------------------------------ chat
    def chat(self, messages: list[dict[str, str]], *,
             model: str | None = None,
             temperature: float = 0.2,
             max_tokens: int | None = None,
             **kwargs: Any) -> dict[str, Any]:
        """Single chat completion. Returns ``{text, model, usage, credits}``."""
        model = model or self.config.default_model
        resp = self._client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs,
        )
        choice = resp.choices[0]
        usage = getattr(resp, "usage", None)
        prompt_t = getattr(usage, "prompt_tokens", 0) or 0
        comp_t = getattr(usage, "completion_tokens", 0) or 0
        credits = self._credits_for(model, prompt_t + comp_t)
        self.tracker.charge(credits, model=model)
        return {
            "text": choice.message.content or "",
            "model": resp.model,
            "usage": {"prompt_tokens": prompt_t, "completion_tokens": comp_t},
            "credits": credits,
            "raw": resp,
        }

    def light_chat(self, messages: list[dict[str, str]], **kwargs: Any) -> dict[str, Any]:
        """Use the cheaper non-Pro model. Useful for planning / summarization."""
        kwargs.setdefault("model", self.config.light_model)
        return self.chat(messages, **kwargs)

    # ------------------------------------------------------------- internals
    @classmethod
    def _credits_for(cls, model: str, total_tokens: int) -> int:
        """Convert tokens to MiMo Credits per Token Plan rules."""
        ratio = cls.PRO_CREDIT_RATIO if "Pro" in model else cls.STD_CREDIT_RATIO
        return total_tokens * ratio
