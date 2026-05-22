# Hermes Agent ↔ MiMo

This toolkit's primary deployment target is [Hermes Agent](https://github.com/NousResearch/hermes-agent), the autonomous-operator framework used to run the entire `mimo-orbit` development workflow.

## Why MiMo for Hermes Agent

Hermes Agent runs cron jobs, multi-platform messaging bots, kanban orchestration, and stealth personas. These produce a high-volume, latency-tolerant workload — exactly where MiMo Token Plan's Credit economics beat per-token pay-as-you-go pricing.

MiMo's Pro tier costs `2 credits / token`; the regular V2.5 model costs `1 credit / token`. A cron-driven research pipeline that fans out to 10 sub-agents per run, scheduled hourly, fits cleanly inside a single Max subscription (~1.6B credits/mo).

## Configuration

In `~/.hermes/config.yaml`:

```yaml
custom_providers:
  mimo:
    base_url: https://api.xiaomimimo.com/v1
    api_key_env: MIMO_API_KEY
    models:
      - mimo/MiMo-V2.5-Pro
      - mimo/MiMo-V2.5

main:
  provider: custom:mimo
  model: mimo/MiMo-V2.5-Pro
```

Then:

```bash
export MIMO_API_KEY=sk-...
hermes
```

## Scripted hand-off

A Hermes skill or cron job can call the `mimo-orbit` CLI to run a deterministic multi-agent plan inside an otherwise-creative Hermes session, e.g.:

```bash
mimo-orbit pipeline "weekly summary of repo activity" --plan plans/weekly.json
```

The Hermes agent receives the structured JSON output and decides whether to send it to Telegram, write it to a kanban card, or schedule a follow-up.
