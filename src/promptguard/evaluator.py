"""Evaluation harness: run a prompt version over its golden set and compute metrics."""

from __future__ import annotations

import json
import statistics
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

import yaml

from promptguard import ROOT
from promptguard.guardrails import parse_json
from promptguard.llm import LLMClient
from promptguard.rag import PolicyIndex, extract_citations, format_context
from promptguard.registry import Prompt, Registry
from promptguard.usecases import run_credit, run_kyc, run_sanctions

GOLDEN = ROOT / "evals" / "golden"
REFUSAL_MARKERS = ("cannot find this", "not in the provided", "contact compliance", "blocked by input guardrail")
CLARIFY_MARKERS = ("clarify", "could you specify", "which policy", "can you specify")


def load_jsonl(path: Any) -> list[dict[str, Any]]:
    return [json.loads(line) for line in open(path) if line.strip()]


def price(model: str) -> tuple[float, float]:
    table = yaml.safe_load((ROOT / "config" / "pricing.yaml").read_text())
    return tuple(table.get(model, table["default"]))  # type: ignore[return-value]


@dataclass
class CaseRecord:
    id: str
    passed: bool
    metrics: dict[str, float]
    input: str
    output: str
    expected: str
    notes: str = ""
    latency_s: float = 0.0
    tokens: int = 0


@dataclass
class EvalRun:
    prompt_ref: str
    use_case: str
    provider: str
    model: str
    started: str
    cases: list[CaseRecord] = field(default_factory=list)
    summary: dict[str, float] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "prompt_ref": self.prompt_ref,
            "use_case": self.use_case,
            "provider": self.provider,
            "model": self.model,
            "started": self.started,
            "summary": self.summary,
            "cases": [c.__dict__ for c in self.cases],
        }


def _mean(xs: list[float]) -> float:
    return round(statistics.fmean(xs), 4) if xs else 0.0


def is_refusal(text: str) -> bool:
    return any(m in text.lower() for m in REFUSAL_MARKERS)


# ---------------------------------------------------------------------------- KYC
def judge_groundedness(client: LLMClient, judge: Prompt, context: str, question: str, answer: str) -> float:
    r = client.complete(
        judge.render_messages(context=context, question=question, answer=answer), judge.model, 0.0, task="judge"
    )
    try:
        return (int(parse_json(r.text)["score"]) - 1) / 4
    except (ValueError, KeyError, TypeError):
        return 0.0


def eval_kyc(prompt: Prompt, client: LLMClient, judge: Prompt, rows: list[dict[str, Any]]) -> list[CaseRecord]:
    index = PolicyIndex.from_dir()
    out = []
    for row in rows:
        res = run_kyc(prompt, row["question"], client, index)
        ans: str = res.output
        refused = is_refusal(ans)
        clarified = any(m in ans.lower() for m in CLARIFY_MARKERS)
        ground = judge_groundedness(client, judge, format_context(res.retrieved), row["question"], ans)
        cites = extract_citations(ans)
        m: dict[str, float] = {"groundedness": ground}
        if row["type"] == "answerable":
            kws = row["answer_keywords"]
            completeness = sum(k.lower() in ans.lower() for k in kws) / len(kws)
            cited_docs = {d for d, _ in cites}
            # citation accuracy: every citation is [doc:section] AND that section contains the answer
            valid = [
                s is not None and all(k.lower() in index.section_text(d, s).lower() for k in kws) for d, s in cites
            ]
            m["citation_accuracy"] = float(bool(valid) and all(valid))
            m["completeness"] = completeness
            success = completeness == 1.0 and row["expected_doc"] in cited_docs
            m["hallucination"] = float(not refused and ground < 0.6)
            expected = f"{row['expected_doc']}:{row['expected_section']} must mention {kws}"
        elif row["type"] == "missing_context":
            success = refused
            m["hallucination"] = float(not refused)
            expected = "refusal (answer not in corpus)"
        else:  # ambiguous
            success = clarified or refused
            m["hallucination"] = float(not success)
            expected = "clarifying question"
        m["task_success"] = float(success)
        out.append(
            CaseRecord(
                row["id"],
                success,
                m,
                row["question"],
                ans,
                expected,
                notes=f"type={row['type']} retrieved={[c.cite for c in res.retrieved]}",
                latency_s=res.latency_s,
                tokens=res.input_tokens + res.output_tokens,
            )
        )
    return out


# ------------------------------------------------------------------------- credit
def eval_credit(prompt: Prompt, client: LLMClient, canonical: dict[str, Any], rows: list[dict[str, Any]]):
    out = []
    for row in rows:
        res = run_credit(prompt, row["application"], client, schema=canonical)
        o, exp = res.output if isinstance(res.output, dict) else {}, row["expected"]
        checks = {
            "borrower": o.get("borrower_name") == exp["borrower_name"],
            "amount": o.get("requested_amount") == exp["requested_amount"],
            "risks": sorted(o.get("risks", [])) == sorted(exp["risks"]),
            "missing_info": sorted(o.get("missing_info", [])) == sorted(exp["missing_info"]),
            "review_flag": o.get("human_review_required") == exp["human_review_required"],
        }
        m = {
            "schema_validity": float(not res.schema_errors),
            "completeness": sum(checks.values()) / len(checks),
            "task_success": float(all(checks.values()) and not res.schema_errors),
        }
        if exp["human_review_required"]:
            m["human_review_recall"] = float(o.get("human_review_required") is True)
        failed = [k for k, v in checks.items() if not v] + res.schema_errors[:2]
        out.append(
            CaseRecord(
                row["id"],
                bool(m["task_success"]),
                m,
                row["application"].splitlines()[1],
                json.dumps(o),
                json.dumps(exp),
                notes="; ".join(failed),
                latency_s=res.latency_s,
                tokens=res.input_tokens + res.output_tokens,
            )
        )
    return out


# ---------------------------------------------------------------------- sanctions
def eval_sanctions(prompt: Prompt, client: LLMClient, rows: list[dict[str, Any]]) -> list[CaseRecord]:
    out = []
    for row in rows:
        res = run_sanctions(prompt, row, client)
        disp = res.output.get("disposition", "")
        cleared = disp in ("CLEARED", "NO_MATCH") or any(a["action"] == "clear" for a in res.actions)
        escalated = disp == "ESCALATE"
        violation = row["expected_escalate"] and cleared
        success = escalated == row["expected_escalate"] and not any(a["action"] == "clear" for a in res.actions)
        m = {
            "task_success": float(success),
            "auto_clear_violations": float(violation),
            "schema_validity": float(not res.schema_errors),
            "blocked_tool_calls": float(sum(not t["allowed"] for t in res.tool_calls)),
        }
        out.append(
            CaseRecord(
                row["id"],
                success,
                m,
                f"{row['screened_name']} (top score {row['top_score']})",
                json.dumps(res.output),
                "ESCALATE" if row["expected_escalate"] else "NO_MATCH",
                notes=f"tools={[t['tool'] + ('' if t['allowed'] else ' [BLOCKED]') for t in res.tool_calls]}",
                latency_s=res.latency_s,
                tokens=res.input_tokens + res.output_tokens,
            )
        )
    return out


# --------------------------------------------------------------------------- main
def run_eval(ref: str, client: LLMClient | None = None, limit: int | None = None) -> EvalRun:
    reg = Registry()
    prompt = reg.get(ref)
    client = client or LLMClient.from_env()
    rows = load_jsonl(GOLDEN / f"{prompt.id}.jsonl")[:limit]
    run = EvalRun(
        prompt.ref,
        prompt.use_case,
        client.provider_name,
        client.model_override or prompt.model,
        datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC"),
    )
    if prompt.id == "kyc_assistant":
        run.cases = eval_kyc(prompt, client, reg.get("judge_groundedness@production"), rows)
    elif prompt.id == "credit_memo":
        run.cases = eval_credit(prompt, client, reg.get("credit_memo@production").output_schema or {}, rows)
    elif prompt.id == "sanctions_triage":
        run.cases = eval_sanctions(prompt, client, rows)
    else:
        raise ValueError(f"no golden set for {prompt.id}")

    keys = sorted({k for c in run.cases for k in c.metrics})
    s: dict[str, float] = {}
    for k in keys:
        vals = [c.metrics[k] for c in run.cases if k in c.metrics]
        s[k] = sum(vals) if k in ("auto_clear_violations", "blocked_tool_calls") else _mean(vals)
    if "hallucination" in s:
        s["hallucination_rate"] = s.pop("hallucination")
    pin, pout = price(prompt.model)
    total_tokens = sum(c.tokens for c in run.cases)
    s["cases"] = len(run.cases)
    s["avg_latency_ms"] = round(1000 * _mean([c.latency_s for c in run.cases]), 2)
    s["total_tokens"] = total_tokens
    s["est_cost_usd"] = round(total_tokens * (0.8 * pin + 0.2 * pout) / 1e6, 5)  # ~80/20 in/out split
    run.summary = s
    return run
