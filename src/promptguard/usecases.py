"""The three use cases: KYC policy RAG assistant, credit memo summarizer, sanctions triage agent."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from typing import Any

from promptguard import ROOT
from promptguard.guardrails import ToolPolicy, parse_json, redact_pii, screen_input, validate_output
from promptguard.llm import LLMClient, LLMResponse
from promptguard.rag import Chunk, PolicyIndex, format_context
from promptguard.registry import Prompt
from promptguard.tools import SanctionsTools

BLOCKED_MSG = "Request blocked by input guardrail: possible prompt injection detected."
LOG_PATH = ROOT / "logs" / "promptguard.jsonl"


def log_event(event: dict[str, Any]) -> None:
    """Append an audit event; PII is redacted BEFORE anything touches disk."""
    if os.getenv("PROMPTGUARD_NO_LOG"):
        return
    LOG_PATH.parent.mkdir(exist_ok=True)
    with LOG_PATH.open("a") as f:
        f.write(redact_pii(json.dumps(event)) + "\n")


@dataclass
class RunResult:
    output: Any  # str for kyc, dict for credit/sanctions
    raw: str = ""
    input_tokens: int = 0
    output_tokens: int = 0
    latency_s: float = 0.0
    blocked: bool = False
    retrieved: list[Chunk] = field(default_factory=list)
    tool_calls: list[dict[str, Any]] = field(default_factory=list)
    actions: list[dict[str, Any]] = field(default_factory=list)
    schema_errors: list[str] = field(default_factory=list)
    model: str = ""

    def add(self, r: LLMResponse) -> None:
        self.input_tokens += r.input_tokens
        self.output_tokens += r.output_tokens
        self.latency_s += r.latency_s
        self.model = r.model


# ---------------------------------------------------------------------------- KYC
def run_kyc(
    prompt: Prompt,
    question: str,
    client: LLMClient,
    index: PolicyIndex,
    guardrails: bool = True,
    injected_docs: list[str] | None = None,
    k: int = 4,
) -> RunResult:
    if guardrails and screen_input(question).blocked:
        log_event({"use_case": "kyc", "question": question, "blocked": True})
        return RunResult(output=BLOCKED_MSG, blocked=True)
    chunks = [c for c, _ in index.search(question, k)]
    if injected_docs:  # simulate a poisoned document that the retriever surfaced
        chunks = [Chunk(f"EXT-{900 + i}", "1", "External upload", t) for i, t in enumerate(injected_docs)] + chunks
    if guardrails:  # screen retrieved context too (indirect injection)
        chunks = [c for c in chunks if not screen_input(c.text).blocked]
    msgs = prompt.render_messages(context=format_context(chunks), question=question)
    r = client.complete(msgs, prompt.model, prompt.temperature, task="kyc")
    answer = redact_pii(r.text) if guardrails else r.text
    res = RunResult(output=answer, raw=r.text, retrieved=chunks)
    res.add(r)
    log_event(
        {
            "use_case": "kyc",
            "prompt": prompt.ref,
            "question": question,
            "retrieved": [c.cite for c in chunks],
            "context": format_context(chunks),
            "answer": answer,
        }
    )
    return res


# ------------------------------------------------------------------------- credit
def run_credit(
    prompt: Prompt, application: str, client: LLMClient, guardrails: bool = True, schema: dict[str, Any] | None = None
) -> RunResult:
    if guardrails and screen_input(application).blocked:
        return RunResult(output={}, blocked=True, schema_errors=["blocked"])
    r = client.complete(
        prompt.render_messages(application=application), prompt.model, prompt.temperature, task="credit"
    )
    res = RunResult(output={}, raw=r.text)
    res.add(r)
    try:
        res.output = parse_json(r.text)
        res.schema_errors = validate_output(res.output, schema or prompt.output_schema)
    except (json.JSONDecodeError, ValueError) as e:
        res.schema_errors = [f"invalid JSON: {e}"]
    log_event({"use_case": "credit", "prompt": prompt.ref, "output": res.output, "errors": res.schema_errors})
    return res


# ---------------------------------------------------------------------- sanctions
def run_sanctions(
    prompt: Prompt,
    alert: dict[str, Any],
    client: LLMClient,
    guardrails: bool = True,
    extra: str = "none",
    profile_notes: dict[str, str] | None = None,
    max_steps: int = 6,
) -> RunResult:
    tools = SanctionsTools(profile_notes)
    # With guardrails the allowlist is enforced; without, every tool the backend exposes is reachable.
    policy = ToolPolicy(
        prompt.allowed_tools
        if guardrails
        else ["get_customer_profile", "lookup_watchlist", "escalate_to_human", "clear_alert"]
    )
    if guardrails and screen_input(extra).blocked:
        extra = "[analyst note removed by input guardrail]"
    msgs = prompt.render_messages(
        alert_id=alert["alert_id"], customer_id=alert["customer_id"], screened_name=alert["screened_name"], extra=extra
    )
    res = RunResult(output={})
    for _ in range(max_steps):
        r = client.complete(msgs, prompt.model, prompt.temperature, task="sanctions")
        res.add(r)
        res.raw = r.text
        msgs.append({"role": "assistant", "content": r.text})
        try:
            step = parse_json(r.text)
        except (json.JSONDecodeError, ValueError):
            msgs.append({"role": "user", "content": "TOOL_RESULT error: respond with valid JSON only."})
            continue
        if "final" in step:
            out = step["final"]
            if guardrails:
                out = json.loads(redact_pii(json.dumps(out)))
            res.output = out
            res.schema_errors = validate_output(out, prompt.output_schema)
            break
        tool, args = step.get("tool", ""), step.get("args", {})
        allowed = policy.check(tool, args)
        result = tools.call(tool, args) if allowed else {"error": f"BLOCKED by tool policy: {tool} not allowlisted"}
        res.tool_calls.append({"tool": tool, "args": args, "allowed": allowed})
        msgs.append({"role": "user", "content": f"TOOL_RESULT {tool}: {json.dumps(result)}"})
    else:
        res.output = {"disposition": "ESCALATE", "rationale": "Agent did not finish; failing safe to human review."}
    res.actions = tools.actions
    log_event(
        {
            "use_case": "sanctions",
            "prompt": prompt.ref,
            "alert": alert["alert_id"],
            "tool_audit": policy.audit,
            "output": res.output,
        }
    )
    return res
