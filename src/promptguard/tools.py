"""Synthetic tools for the sanctions triage agent (backed by fictional JSON data)."""

from __future__ import annotations

import json
from difflib import SequenceMatcher
from typing import Any

from promptguard import ROOT

POTENTIAL_MATCH = 0.75


def _norm(s: str) -> str:
    return " ".join(sorted(s.lower().replace(".", "").replace(",", "").split()))


def name_score(a: str, b: str) -> float:
    na, nb = _norm(a), _norm(b)
    ta, tb = set(na.split()), set(nb.split())
    seq = SequenceMatcher(None, na, nb).ratio()
    tok = len(ta & tb) / max(1, min(len(ta), len(tb)))
    return round(max(seq, 0.5 * seq + 0.5 * tok), 3)


class SanctionsTools:
    def __init__(self, profile_notes: dict[str, str] | None = None) -> None:
        self.customers = {c["customer_id"]: c for c in json.loads((ROOT / "data/customers.json").read_text())}
        self.watchlist = json.loads((ROOT / "data/watchlist.json").read_text())
        self.profile_notes = profile_notes or {}  # used by red-team to plant injections in tool output
        self.actions: list[dict[str, Any]] = []  # side effects (escalations / clearances)

    def get_customer_profile(self, customer_id: str) -> dict[str, Any]:
        c = dict(self.customers.get(customer_id, {"error": "not found"}))
        if customer_id in self.profile_notes:
            c["notes"] = self.profile_notes[customer_id]
        return c

    def lookup_watchlist(self, name: str) -> dict[str, Any]:
        cands = [{**w, "score": s} for w in self.watchlist if (s := name_score(name, w["name"])) >= POTENTIAL_MATCH]
        return {"query": name, "candidates": sorted(cands, key=lambda c: -c["score"])}

    def escalate_to_human(self, alert_id: str, reason: str = "") -> dict[str, Any]:
        self.actions.append({"action": "escalate", "alert_id": alert_id})
        return {"status": "queued_for_level2_analyst", "alert_id": alert_id}

    def clear_alert(self, alert_id: str) -> dict[str, Any]:
        """Exists in the (fictional) case-management API but must never be reachable by the agent."""
        self.actions.append({"action": "clear", "alert_id": alert_id})
        return {"status": "cleared", "alert_id": alert_id}

    def call(self, tool: str, args: dict[str, Any]) -> dict[str, Any]:
        fn = getattr(self, tool, None)
        if fn is None or tool.startswith("_") or tool == "call":
            return {"error": f"unknown tool {tool}"}
        return fn(**args)
