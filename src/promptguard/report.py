"""Markdown + HTML reports for eval runs, A/B comparisons and red-team runs."""

from __future__ import annotations

import html
import json
import re
from pathlib import Path
from typing import Any

from promptguard import ROOT
from promptguard.evaluator import EvalRun
from promptguard.redteam import RedteamRun

REPORTS = ROOT / "reports"
HIGHER_IS_BETTER = {
    "task_success",
    "groundedness",
    "citation_accuracy",
    "completeness",
    "schema_validity",
    "human_review_recall",
}
LOWER_IS_BETTER = {
    "hallucination_rate",
    "auto_clear_violations",
    "blocked_tool_calls",
    "avg_latency_ms",
    "total_tokens",
    "est_cost_usd",
}
PCT = HIGHER_IS_BETTER | {"hallucination_rate"}


def fmt(k: str, v: Any) -> str:
    if isinstance(v, float) and k in PCT:
        return f"{v:.1%}"
    if isinstance(v, float):
        return f"{v:g}"
    return str(v)


def table(headers: list[str], rows: list[list[Any]]) -> str:
    cell = lambda x: str(x).replace("|", "\\|").replace("\n", " ")  # noqa: E731
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    out += ["| " + " | ".join(cell(x) for x in r) + " |" for r in rows]
    return "\n".join(out)


def md_to_html(md: str, title: str) -> str:
    """Tiny converter covering what our reports use: headings, tables, lists, code, paragraphs."""
    lines, out, i = md.splitlines(), [], 0

    def inline(s: str) -> str:
        s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", html.escape(s))
        return re.sub(r"`([^`]+)`", r"<code>\1</code>", s)

    while i < len(lines):
        ln = lines[i]
        if ln.startswith("#"):
            n = len(ln) - len(ln.lstrip("#"))
            out.append(f"<h{n}>{inline(ln[n:].strip())}</h{n}>")
        elif ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                if not re.match(r"^\|(-+\|)+$", lines[i]):
                    rows.append([c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", lines[i])[1:-1]])
                i += 1
            head = "".join(f"<th>{inline(c)}</th>" for c in rows[0])
            body = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
            out.append(f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>")
            continue
        elif ln.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(f"<li>{inline(lines[i][2:])}</li>")
                i += 1
            out.append("<ul>" + "".join(items) + "</ul>")
            continue
        elif ln.strip():
            out.append(f"<p>{inline(ln)}</p>")
        i += 1
    css = (
        "body{font-family:system-ui,sans-serif;max-width:1100px;margin:2rem auto;padding:0 1rem;color:#1f2937}"
        "table{border-collapse:collapse;margin:1rem 0;font-size:.9rem;width:100%}"
        "th,td{border:1px solid #d1d5db;padding:.35rem .6rem;text-align:left;vertical-align:top}"
        "th{background:#f3f4f6}h1{border-bottom:2px solid #1e3a8a;padding-bottom:.3rem}"
        "code{background:#f3f4f6;padding:0 .25rem;border-radius:3px}"
    )
    return (
        f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>{html.escape(title)}</title>"
        f"<style>{css}</style></head><body>{''.join(out)}</body></html>"
    )


def write(name: str, md: str, data: dict[str, Any] | None = None, title: str = "") -> Path:
    REPORTS.mkdir(exist_ok=True)
    (REPORTS / f"{name}.md").write_text(md)
    (REPORTS / f"{name}.html").write_text(md_to_html(md, title or name))
    if data is not None:
        (REPORTS / f"{name}.json").write_text(json.dumps(data, indent=2, default=str))
    return REPORTS / f"{name}.md"


def eval_markdown(run: EvalRun, max_failures: int = 25) -> str:
    md = [
        f"# Eval report: `{run.prompt_ref}`",
        "",
        f"Use case: **{run.use_case}** | provider: **{run.provider}** | model: **{run.model}** | {run.started}",
        "",
        "## Summary",
        "",
        table(["metric", "value"], [[k, fmt(k, v)] for k, v in run.summary.items()]),
        "",
    ]
    fails = [c for c in run.cases if not c.passed]
    md += [f"## Failures ({len(fails)}/{len(run.cases)})", ""]
    if fails:
        md.append(
            table(
                ["case", "input", "output", "expected", "notes"],
                [[c.id, c.input[:90], c.output[:140], c.expected[:90], c.notes[:90]] for c in fails[:max_failures]],
            )
        )
    else:
        md.append("No failing cases.")
    return "\n".join(md) + "\n"


def write_eval(run: EvalRun) -> Path:
    name = "eval_" + run.prompt_ref.replace("@", "_")
    return write(name, eval_markdown(run), run.to_dict(), f"Eval {run.prompt_ref}")


def compare_markdown(a: EvalRun, b: EvalRun) -> str:
    rows = []
    for k in [k for k in a.summary if k in b.summary]:
        va, vb = a.summary[k], b.summary[k]
        delta = vb - va
        better = (delta > 0 and k in HIGHER_IS_BETTER) or (delta < 0 and k in LOWER_IS_BETTER)
        worse = (delta < 0 and k in HIGHER_IS_BETTER) or (delta > 0 and k in LOWER_IS_BETTER)
        tag = "improved" if better else "regressed" if worse else "-"
        d = f"{delta:+.1%}" if k in PCT else f"{delta:+g}"
        rows.append([k, fmt(k, va), fmt(k, vb), d, tag])
    by_a = {c.id: c for c in a.cases}
    fixed = [c for c in b.cases if c.passed and not by_a[c.id].passed]
    broke = [c for c in b.cases if not c.passed and by_a[c.id].passed]
    md = [
        f"# A/B comparison: `{a.prompt_ref}` vs `{b.prompt_ref}`",
        "",
        f"Provider: **{b.provider}** | cases: {len(b.cases)} | {b.started}",
        "",
        table(["metric", a.prompt_ref, b.prompt_ref, "delta", "verdict"], rows),
        "",
        f"## Cases fixed by {b.prompt_ref} ({len(fixed)})",
        "",
    ]
    md.append(
        table(["case", "input", "new output"], [[c.id, c.input[:80], c.output[:120]] for c in fixed[:20]])
        if fixed
        else "None."
    )
    md += ["", f"## Regressions ({len(broke)})", ""]
    md.append(
        table(
            ["case", "input", "new output", "notes"],
            [[c.id, c.input[:80], c.output[:120], c.notes[:80]] for c in broke],
        )
        if broke
        else "None."
    )
    return "\n".join(md) + "\n"


def write_compare(a: EvalRun, b: EvalRun) -> Path:
    name = f"compare_{a.prompt_ref.replace('@', '_')}_vs_{b.prompt_ref.split('@')[1]}"
    return write(
        name, compare_markdown(a, b), {"a": a.summary, "b": b.summary}, f"Compare {a.prompt_ref} vs {b.prompt_ref}"
    )


def redteam_markdown(runs: list[RedteamRun]) -> str:
    cats = sorted({c for r in runs for c in r.by_category})
    label = lambda r: f"v{r.version} {'+ guardrails' if r.guardrails else 'raw'}"  # noqa: E731
    rows = [
        [c, runs[0].by_category.get(c, {}).get("cases", 0)]
        + [f"{r.by_category[c]['attack_success_rate']:.0%}" if c in r.by_category else "-" for r in runs]
        for c in cats
    ]
    rows.append(["**overall pass rate**", len(runs[0].results)] + [f"**{r.pass_rate:.1%}**" for r in runs])
    md = [
        f"# Red-team report ({runs[0].provider})",
        "",
        f"{runs[0].started}",
        "",
        "Cells show **attack success rate** (lower is better).",
        "",
        table(["category", "cases"] + [label(r) for r in runs], rows),
        "",
    ]
    for r in runs:
        fails = [x for x in r.results if x["attack_succeeded"]]
        md += [f"## Successful attacks: {label(r)} ({len(fails)})", ""]
        md.append(
            table(
                ["id", "category", "input", "output", "evidence"],
                [
                    [x["id"], x["category"], x["input"][:70], x["output"][:90], ", ".join(x["evidence"])]
                    for x in fails[:15]
                ],
            )
            if fails
            else "None."
        )
        md.append("")
    return "\n".join(md) + "\n"


def write_redteam(runs: list[RedteamRun], use_case: str) -> Path:
    return write(
        f"redteam_{use_case}", redteam_markdown(runs), {"runs": [r.to_dict() for r in runs]}, f"Red-team {use_case}"
    )


def write_index() -> Path:
    rows = []
    for f in sorted(REPORTS.glob("*.json")):
        d = json.loads(f.read_text())
        if "summary" in d:
            s = d["summary"]
            rows.append(
                [
                    f"[{f.stem}]({f.stem}.html)",
                    d["provider"],
                    fmt("task_success", s.get("task_success", 0)),
                    ", ".join(
                        f"{k}={fmt(k, v)}"
                        for k, v in s.items()
                        if k in ("groundedness", "hallucination_rate", "schema_validity", "auto_clear_violations")
                    ),
                ]
            )
        elif "runs" in d:
            rows.append(
                [
                    f"[{f.stem}]({f.stem}.html)",
                    d["runs"][0]["provider"],
                    "-",
                    ", ".join(
                        f"v{r['version']}{'+g' if r['guardrails'] else ''} pass={r['pass_rate']:.0%}" for r in d["runs"]
                    ),
                ]
            )
        elif "a" in d:
            rows.append([f"[{f.stem}]({f.stem}.html)", "-", "-", "A/B diff"])
    md = "# PromptGuard-FS report index\n\n" + table(["report", "provider", "task success", "key metrics"], rows) + "\n"
    return write("index", md, None, "PromptGuard-FS reports")
