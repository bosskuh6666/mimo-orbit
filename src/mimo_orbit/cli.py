"""Typer CLI: `mimo-orbit ...`."""
from __future__ import annotations

import json
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from . import Client, Pipeline, long_chain
from .pipeline import Step
from .agents import AgentRole

app = typer.Typer(
    name="mimo-orbit",
    help="Multi-agent orchestration toolkit for Xiaomi MiMo V2.5.",
    no_args_is_help=True,
)
console = Console()


@app.command()
def chat(
    prompt: str = typer.Argument(..., help="Prompt to send."),
    model: str | None = typer.Option(None, "--model", "-m"),
    light: bool = typer.Option(False, "--light", help="Use the cheaper non-Pro model."),
):
    """One-shot chat call. Useful for sanity checks."""
    c = Client()
    fn = c.light_chat if light else c.chat
    result = fn([{"role": "user", "content": prompt}], model=model) if model else fn(
        [{"role": "user", "content": prompt}]
    )
    console.print(result["text"])
    console.print(
        f"\n[dim]model={result['model']}  "
        f"tokens={result['usage']['prompt_tokens']}+"
        f"{result['usage']['completion_tokens']}  "
        f"credits={result['credits']:,}[/dim]"
    )


@app.command("long-chain")
def long_chain_cmd(
    question: str = typer.Argument(...),
    iterations: int = typer.Option(3, "--iterations", "-n", min=1, max=8),
    save: Path | None = typer.Option(None, "--save", help="Write trace JSON to file."),
):
    """Run a THOUGHT -> CRITIQUE -> REVISE loop ``iterations`` times."""
    out = long_chain(question, iterations=iterations)
    console.rule("Final answer")
    console.print(out["answer"])
    console.print(f"\n[dim]total_credits={out['total_credits']:,}[/dim]")
    if save:
        save.write_text(json.dumps(out, indent=2))
        console.print(f"[green]saved trace to {save}[/green]")


@app.command()
def pipeline(
    goal: str = typer.Argument(..., help="High level goal."),
    plan: Path = typer.Option(
        Path("examples/plan.default.json"),
        "--plan",
        help="Plan JSON: list of {role, instruction}.",
    ),
):
    """Run a multi-agent pipeline with the given plan file."""
    raw = json.loads(plan.read_text())
    steps = [Step(role=AgentRole(s["role"]), instruction=s["instruction"]) for s in raw]
    p = Pipeline()
    result = p.run(goal, steps)

    table = Table(title="Pipeline transcript")
    table.add_column("#")
    table.add_column("role")
    table.add_column("model")
    table.add_column("credits", justify="right")
    for s in result.transcript:
        table.add_row(str(s["i"]), s["role"], s["model"], f"{s['credits']:,}")
    console.print(table)

    console.rule("Final output")
    console.print(result.final_output)
    console.print(f"\n[dim]total_credits={result.total_credits:,}[/dim]")


if __name__ == "__main__":
    app()
