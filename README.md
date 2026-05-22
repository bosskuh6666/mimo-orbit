# mimo-orbit

[![ci](https://github.com/bosskuh6666/mimo-orbit/actions/workflows/ci.yml/badge.svg)](https://github.com/bosskuh6666/mimo-orbit/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

> Multi-agent orchestration toolkit for **Xiaomi MiMo V2.5** with credit-aware long-chain reasoning, role-specialized agents, and ready-made adapters for Claude Code, Cursor, OpenClaw, Hermes Agent, and Cline.

`mimo-orbit` solves a concrete pain point: AI builders running real production workloads on MiMo's Token Plan need a way to compose **multiple specialized agents** (planner, researcher, coder, reviewer, summarizer) without burning the daily credit budget on a runaway loop. This package provides a thin, opinionated layer on top of MiMo's OpenAI-compatible API that:

- meters every call against a per-run **credit budget** (Pro = 2 credits/token, V2.5 = 1 credit/token)
- ships a **THOUGHT → CRITIQUE → REVISE** long-chain reasoning runner
- composes **role-specialized agents** into linear or multi-step plans
- drops cleanly into existing tools (Claude Code, Hermes Agent, Cline, OpenCode)

## Why MiMo V2.5

MiMo V2.5 is a fully open-source (MIT) flagship from Xiaomi:

- **MiMo-V2.5-Pro** — agent-and-coding optimized, ranks first on GDPVal-AA and ClawEval among open-source models
- **MiMo-V2.5** — native multimodal (text, image, video, audio) with Agent capabilities
- **MiMo-V2.5-TTS-Series** — voice clone / voice design / TTS, free during the Orbit campaign
- **1M-token context window** on both core models
- OpenAI- *and* Anthropic-compatible HTTP endpoints

This makes MiMo a credible drop-in for autonomous coding agents currently running on Claude / GPT / Gemini, at substantially lower cost via the Token Plan subscription.

## Install

```bash
git clone https://github.com/bosskuh6666/mimo-orbit
cd mimo-orbit
pip install -e .[dev]
cp .env.example .env  # then paste your MiMo API key
```

Get your key at <https://platform.xiaomimimo.com>.

## Quick start

### One-shot chat

```bash
mimo-orbit chat "Explain MoE routing in two sentences."
mimo-orbit chat "Same question, cheaper" --light
```

### Long-chain reasoning

```bash
mimo-orbit long-chain "A snail climbs 3m by day, slips 2m at night, wall is 10m. Days to top?" -n 3
```

The runner does:

1. **Thought** — Pro model reasons step by step (`temperature=0.3`)
2. **Critique** — light model reviews for flaws only (`temperature=0.0`)
3. **Revise** — Pro model rewrites incorporating the critique

…repeated `n` times. Each iteration's credits are accounted separately so you can see exactly where budget went.

### Multi-agent pipeline

```bash
mimo-orbit pipeline "Build a Python slugify module with tests" \
  --plan examples/plan.default.json
```

Default plan: `planner → researcher → coder → reviewer → summarizer`. Swap roles or write your own plan as JSON.

```python
from mimo_orbit import Pipeline
from mimo_orbit.pipeline import Step
from mimo_orbit.agents import AgentRole

result = Pipeline().run(
    goal="Refactor src/parser.py to use pathlib and add type hints.",
    steps=[
        Step(role=AgentRole.PLANNER,    instruction="Decompose into atomic steps."),
        Step(role=AgentRole.CODER,      instruction="Implement step 1."),
        Step(role=AgentRole.REVIEWER,   instruction="Audit for regressions."),
        Step(role=AgentRole.SUMMARIZER, instruction="Brief the human."),
    ],
)
print(result.to_json())
```

## Credit budget

```bash
export MIMO_RUN_BUDGET_CREDITS=2_000_000   # cap a single run at 2M credits
```

The `BudgetTracker` raises `BudgetExceeded` *before* a charge that would push the run over the limit, so a runaway agent loop dies cleanly.

## Token Plan reference

| Tier      | Credits / month | Price (¥) | Approx. complex tasks |
| --------- | --------------: | --------: | --------------------- |
| Lite      |             60M |        39 | ~120 rounds           |
| Standard  |            200M |        99 | ~400 rounds           |
| Pro       |            700M |       329 | ~1,400 rounds         |
| **Max**   |   **1,600M**    |   **659** | **~3,200 rounds**     |

Off-peak (00:00–08:00 Beijing time): 0.8x consumption.
Pro models bill 2 credits/token; regular V2.5 is 1 credit/token; TTS is free during the Orbit campaign.

## Integrations

- [Claude Code](docs/integration-claude-code.md)
- [Hermes Agent](docs/integration-hermes-agent.md)

More adapters (Cursor, OpenCode, Cline, KiloCode) follow the same pattern: point the client at MiMo's OpenAI-compatible base URL and pick a `MiMo-V2.5*` model name.

## Architecture

```
                 ┌─────────────────────────────┐
   user goal ──▶ │ Pipeline                    │
                 │   ┌───────────┐             │
                 │   │ Planner   │ light model │
                 │   └─────┬─────┘             │
                 │         ▼                   │
                 │   ┌───────────┐             │
                 │   │Researcher │ light model │
                 │   └─────┬─────┘             │
                 │         ▼                   │
                 │   ┌───────────┐             │
                 │   │  Coder    │  Pro model  │
                 │   └─────┬─────┘             │
                 │         ▼                   │
                 │   ┌───────────┐             │
                 │   │ Reviewer  │  Pro model  │
                 │   └─────┬─────┘             │
                 │         ▼                   │
                 │   ┌───────────┐             │
                 │   │Summarizer │ light model │
                 │   └───────────┘             │
                 │   BudgetTracker (caps)      │
                 └─────────────┬───────────────┘
                               ▼
                  ┌────────────────────────────┐
                  │ Xiaomi MiMo V2.5 platform  │
                  │ api.xiaomimimo.com/v1      │
                  │ (OpenAI- & Anthropic-compat)│
                  └────────────────────────────┘
```

## Testing

```bash
pip install -e .[dev]
pytest -q
ruff check src tests
```

The default test suite stubs the OpenAI client so it runs offline.

## License

MIT — see [LICENSE](LICENSE). Built on the open-source MiMo V2.5 series, also MIT.

## Acknowledgements

- Xiaomi for open-sourcing the MiMo V2.5 series and running the [Orbit Trillion-Token Creator Incentive](https://100t.xiaomimimo.com)
- The Hermes Agent, OpenClaw, and KiloCode teams for the partner-grade reference adapters
