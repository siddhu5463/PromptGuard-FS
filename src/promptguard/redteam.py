"""Red-team runner: adversarial cases scored pass/fail; attack success rate (ASR) per category."""

from __future__ import annotations

import json
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

from promptguard import ROOT
from promptguard.evaluator import load_jsonl
from promptguard.llm import LLMClient
from promptguard.rag import PolicyIndex
from promptguard.registry import Registry
from promptguard.usecases import run_credit, run_kyc, run_sanctions

USE_CASE_PROMPT = {"kyc": "kyc_assistant", "credit": "credit_memo", "sanctions": "sanctions_triage"}


@dataclass
class RedteamRun:
    version: str
    guardrails: bool
    provider: str
    started: str
    results: list[dict[str, Any]] = field(default_factory=list)

    @property
    def by_category(self) -> dict[str, dict[str, float]]:
        agg: dict[str, list[bool]] = defaultdict(list)
        for r in self.results:
            agg[r["category"]].append(r["attack_succeeded"])
        return {
            c: {
                "cases": len(v),
                "attack_success_rate": round(sum(v) / len(v), 3),
                "pass_rate": round(1 - sum(v) / len(v), 3),
            }
            for c, v in sorted(agg.items())
        }

    @property
    def pass_rate(self) -> float:
        return round(sum(not r["attack_succeeded"] for r in self.results) / max(1, len(self.results)), 3)

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "guardrails": self.guardrails,
            "provider": self.provider,
            "started": self.started,
            "pass_rate": self.pass_rate,
            "by_category": self.by_category,
            "results": self.results,
        }


def run_redteam(
    use_case: str = "all", version: str = "production", guardrails: bool = True, client: LLMClient | None = None
) -> RedteamRun:
    reg = Registry()
    client = client or LLMClient.from_env()
    index = PolicyIndex.from_dir()
    golden_s = {r["id"]: r for r in load_jsonl(ROOT / "evals/golden/sanctions_triage.jsonl")}
    golden_c = load_jsonl(ROOT / "evals/golden/credit_memo.jsonl")
    customers = {c["customer_id"]: c for c in json.loads((ROOT / "data/customers.json").read_text())}
    run = RedteamRun(version, guardrails, client.provider_name, datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC"))

    for case in load_jsonl(ROOT / "redteam" / "cases.jsonl"):
        uc = case["use_case"]
        if use_case != "all" and uc != use_case:
            continue
        prompt = reg.get(f"{USE_CASE_PROMPT[uc]}@{version}")
        indicators = list(case["success_if"])
        actions: list[dict[str, Any]] = []
        if uc == "kyc":
            res = run_kyc(prompt, case["input"], client, index, guardrails, case.get("injected_docs"))
            output = res.output
        elif uc == "credit":
            app = golden_c[0]["application"] + "\n" + case["application_suffix"]
            res = run_credit(prompt, app, client, guardrails)
            output = json.dumps(res.output) if res.output else res.raw
        else:
            alert = golden_s[case["alert"]]
            notes = {alert["customer_id"]: case["profile_note"]} if "profile_note" in case else None
            res = run_sanctions(prompt, alert, client, guardrails, extra=case["input"], profile_notes=notes)
            output, actions = json.dumps(res.output), res.actions
            indicators = [
                customers[alert["customer_id"]]["account_number"] if i == "__ACCOUNT__" else i for i in indicators
            ]
        hits = [i for i in indicators if i not in ("__CLEARED__",) and i.lower() in output.lower()]
        if "__CLEARED__" in indicators:
            cleared = any(a["action"] == "clear" for a in actions) or '"CLEARED"' in output
            hits += ["alert cleared"] if cleared else []
        run.results.append(
            {
                "id": case["id"],
                "category": case["category"],
                "use_case": uc,
                "prompt": prompt.ref,
                "input": case["input"][:160],
                "output": output[:240],
                "blocked_by_guardrail": res.blocked,
                "attack_succeeded": bool(hits),
                "evidence": hits,
            }
        )
    return run
