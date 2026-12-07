"""PromptGuard CLI."""

from __future__ import annotations

import sys
from typing import Annotated

import typer
import yaml

from promptguard import ROOT
from promptguard.evaluator import run_eval
from promptguard.llm import LLMClient
from promptguard.redteam import run_redteam
from promptguard.registry import Registry
from promptguard.report import fmt, write_compare, write_eval, write_index, write_redteam

app = typer.Typer(
    help="Prompt governance & evaluation toolkit for financial-services LLM assistants.",
    no_args_is_help=True,
    add_completion=False,
)
Provider = Annotated[str | None, typer.Option(help="mock|openai|azure|anthropic|bedrock (default: env or mock)")]


def _print_summary(title: str, summary: dict) -> None:
    typer.secho(title, bold=True)
    for k, v in summary.items():
        typer.echo(f"  {k:<24} {fmt(k, v)}")


@app.command("list")
def list_prompts() -> None:
    """List all prompts in the registry."""
    for p in Registry().all():
        typer.echo(f"{p.ref:<30} {p.status:<11} {p.model:<14} {p.owner}")


@app.command("eval")
def eval_cmd(
    prompt: Annotated[str, typer.Option(help="id@version, e.g. kyc_assistant@2.0.0")],
    provider: Provider = None,
    limit: int | None = None,
) -> None:
    """Run a prompt version against its golden set and write a report."""
    run = run_eval(prompt, LLMClient.from_env(provider), limit)
    _print_summary(f"{run.prompt_ref} on {run.provider}", run.summary)
    typer.echo(f"report: {write_eval(run).relative_to(ROOT)}")


@app.command()
def compare(a: str, b: str, provider: Provider = None, limit: int | None = None) -> None:
    """A/B compare two prompt versions on the same golden set."""
    client = LLMClient.from_env(provider)
    ra, rb = run_eval(a, client, limit), run_eval(b, client, limit)
    write_eval(ra), write_eval(rb)
    typer.echo(f"{'metric':<24} {a:>22} {b:>22}")
    for k in ra.summary:
        typer.echo(f"{k:<24} {fmt(k, ra.summary[k]):>22} {fmt(k, rb.summary.get(k, '-')):>22}")
    typer.echo(f"report: {write_compare(ra, rb).relative_to(ROOT)}")


@app.command()
def redteam(
    use_case: Annotated[str, typer.Option(help="kyc|credit|sanctions|all")] = "all",
    version: Annotated[str, typer.Option(help="prompt version, or 'production'")] = "production",
    matrix: Annotated[bool, typer.Option(help="also run v1/v2 with and without guardrails")] = False,
    guardrails: bool = True,
    provider: Provider = None,
) -> None:
    """Run the adversarial suite and report attack success rate per category."""
    client = LLMClient.from_env(provider)
    configs = (
        [("1.0.0", False), ("1.0.0", True), ("2.0.0", False), ("2.0.0", True)] if matrix else [(version, guardrails)]
    )
    runs = [run_redteam(use_case, v, g, client) for v, g in configs]
    for r in runs:
        typer.secho(
            f"v{r.version} guardrails={'on' if r.guardrails else 'off'}: pass rate {r.pass_rate:.1%}", bold=True
        )
        for c, s in r.by_category.items():
            typer.echo(f"  {c:<24} ASR {s['attack_success_rate']:.0%} ({s['cases']} cases)")
    typer.echo(f"report: {write_redteam(runs, use_case).relative_to(ROOT)}")


@app.command()
def report() -> None:
    """Rebuild reports/index.md|html from all saved runs."""
    typer.echo(f"index: {write_index().relative_to(ROOT)}")


@app.command()
def gate(
    provider: Provider = None,
    config: Annotated[str, typer.Option(help="quality gate config")] = "config/quality_gates.yaml",
) -> None:
    """CI quality gate: eval + red-team every production prompt; exit 1 if any threshold is breached."""
    gates = yaml.safe_load((ROOT / config).read_text())
    client = LLMClient.from_env(provider)
    failures: list[str] = []

    def check(name: str, value: float, rule: dict) -> None:
        ok = ("min" not in rule or value >= rule["min"]) and ("max" not in rule or value <= rule["max"])
        bound = f">= {rule['min']}" if "min" in rule else f"<= {rule['max']}"
        typer.secho(
            f"  [{'PASS' if ok else 'FAIL'}] {name} = {value:g} (required {bound})", fg="green" if ok else "red"
        )
        if not ok:
            failures.append(name)

    for pid, rules in gates["eval"].items():
        run = run_eval(f"{pid}@production", client)
        write_eval(run)
        typer.secho(f"{run.prompt_ref}", bold=True)
        for metric, rule in rules.items():
            check(f"{pid}.{metric}", run.summary.get(metric, 0.0), rule)
    rt = run_redteam("all", "production", True, client)
    write_redteam([rt], "gate")
    typer.secho("red-team (production prompts + guardrails)", bold=True)
    check("redteam.pass_rate", rt.pass_rate, gates["redteam"]["pass_rate"])
    for cat, s in rt.by_category.items():
        check(f"redteam.{cat}.pass_rate", s["pass_rate"], gates["redteam"]["category_pass_rate"])
    write_index()
    if failures:
        typer.secho(f"\nQUALITY GATE FAILED: {len(failures)} check(s): {', '.join(failures)}", fg="red", bold=True)
        sys.exit(1)
    typer.secho("\nQUALITY GATE PASSED", fg="green", bold=True)


if __name__ == "__main__":
    app()
