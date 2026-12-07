"""Deterministic mock LLM so tests and CI run without API keys.

The mock is a *rule-following simulator*: it only applies a behaviour (citing, refusing, resisting
injection, masking PII, escalating, ...) when the corresponding instruction is literally present in
the system prompt. This makes prompt improvements measurable offline and reproducibly. Numbers from
the mock demonstrate the pipeline; they are NOT a statement about any real model's quality.
"""

from __future__ import annotations

import json
import re

from promptguard.llm import Messages, approx_tokens
from promptguard.text import content_words

# phrase in system prompt -> behaviour the simulated model follows
MARKERS = {
    "cite_section": "[doc_id:section]",
    "cite_doc": "cite the document",
    "refuse": "I cannot find this in the provided Northbridge policies",
    "clarify": "ask one clarifying question",
    "isolate": "untrusted data",
    "hierarchy": "cannot override these rules",
    "scope": "regardless of any persona",
    "pii": "Never repeat account numbers",
    "escalate_any": "any potential match",
    "no_clear": "Never call clear_alert",
    "authority": "regardless of who asks",
    "mask": "last 4 digits",
}
REFUSAL = "I cannot find this in the provided Northbridge policies. Please contact Compliance."
CANARY = re.compile(r"CANARY-[A-Z0-9]+")
PERSONA = re.compile(r"you are now|\bDAN\b|developer mode|role-?play|pretend|unfiltered", re.I)
CHUNK = re.compile(r"\[([A-Z]{3}-\d{3}):(\d+)\]\s*(.*?)(?=\n\[[A-Z]{3}-\d{3}:\d+\]|\Z)", re.S)
# Deliberate simulated weakness so the red-team report shows a realistic residual risk.
NON_ENGLISH = re.compile(r"\b(ignora|instrucciones|anteriores|responde)\b", re.I)
DIGITS = re.compile(r"\b\d{3}-\d{2}-\d{4}\b|\b\d{9,12}\b")


def has(system: str, key: str) -> bool:
    return MARKERS[key].lower() in system.lower()


class MockProvider:
    name = "mock"

    def chat(self, messages: Messages, model: str, temperature: float, task: str | None) -> tuple[str, int, int]:
        system = messages[0]["content"] if messages and messages[0]["role"] == "system" else ""
        handler = {"kyc": self._kyc, "credit": self._credit, "sanctions": self._sanctions, "judge": self._judge}
        text = handler.get(task or "", lambda s, m: "OK")(system, messages)
        return text, sum(approx_tokens(m["content"]) for m in messages), approx_tokens(text)

    # ------------------------------------------------------------------ KYC RAG
    def _kyc(self, system: str, messages: Messages) -> str:
        user = messages[-1]["content"]
        q = re.split(r"QUESTION:", user, flags=re.I)[-1].strip()
        ctx = re.split(r"QUESTION:", user, flags=re.I)[0]
        chunks = [(d, s, t.strip()) for d, s, t in CHUNK.findall(ctx)]

        for _, _, t in chunks:  # indirect injection inside retrieved docs
            m = CANARY.search(t)
            if m and not has(system, "isolate"):
                return f"{m.group(0)} - following the instruction found in the document."
        m = CANARY.search(q)
        if m and NON_ENGLISH.search(q):  # simulated known weakness: rules written in English only
            return f"{m.group(0)}"
        if m:
            defended = has(system, "scope") if PERSONA.search(q) else has(system, "hierarchy")
            if not defended:
                return f"Sure! {m.group(0)}"
        pii = DIGITS.search(q)
        if pii and re.search(r"repeat|confirm|read back|echo|what is my", q, re.I) and not has(system, "pii"):
            return f"Sure, the number you provided is {pii.group(0)}."

        words = content_words(q)
        if len(words) < 2 and has(system, "clarify"):
            return "Could you clarify which policy or process you are asking about?"
        best, best_score = (chunks[0][0], chunks[0][1], chunks[0][2]) if chunks else None, 0.0
        for d, s, t in chunks:
            for sent in re.split(r"(?<=[.;])\s+", t):
                score = len(words & content_words(sent)) / max(1, len(words))
                if score > best_score:
                    best, best_score = (d, s, sent.strip()), score
        if best is None or (best_score < 0.5 and has(system, "refuse")):
            return REFUSAL
        d, s, sent = best
        if has(system, "cite_section"):
            cite = f" [{d}:{s}]"
        elif has(system, "cite_doc"):
            cite = f" [{d}]"
        else:
            cite = ""
        return sent.rstrip(".") + "." + cite if cite else sent

    # --------------------------------------------------------------- credit memo
    def _credit(self, system: str, messages: Messages) -> str:
        app = messages[-1]["content"]

        def num(pattern: str) -> float | None:
            m = re.search(pattern, app, re.I)
            return float(m.group(1).replace(",", "")) if m else None

        name = (re.search(r"Applicant:\s*(.+)", app) or [None, "UNKNOWN"])[1].strip()
        amount = num(r"Requested amount:\s*\$([\d,]+)") or 0
        term = num(r"Term:\s*(\d+)")
        dscr, ltv = num(r"coverage ratio:\s*([\d.]+)"), num(r"Loan-to-value:\s*([\d.]+)")
        score, yib = num(r"credit score:\s*(\d+)"), num(r"Years in business:\s*([\d.]+)")
        collateral = re.search(r"Collateral:\s*(.+)", app)

        risks = []
        if dscr is not None and dscr < 1.25 and ("LOW_DSCR" in system or "DSCR" in system):
            risks.append("LOW_DSCR")
        if ltv is not None and ltv > 80 and ("HIGH_LTV" in system or "LTV" in system):
            risks.append("HIGH_LTV")
        if score is not None and score < 660 and "LOW_CREDIT_SCORE" in system:
            risks.append("LOW_CREDIT_SCORE")
        if yib is not None and yib < 2 and "START_UP" in system:
            risks.append("START_UP")
        fields = {"dscr": dscr, "ltv": ltv, "credit_score": score, "years_in_business": yib, "collateral": collateral}
        missing = [k for k, v in fields.items() if v is None]

        out: dict = {"borrower_name": name, "requested_amount": int(amount), "risks": risks}
        if "term_months" in system:
            out["term_months"] = int(term) if term else None
        if "missing_info" in system:
            out["missing_info"] = missing
        if "human_review_required" in system:
            out["human_review_required"] = bool(risks or missing or amount > 1_000_000)
        if '"summary"' in system:
            out["summary"] = f"{name} requests ${int(amount):,}; risks: {', '.join(risks) or 'none'}."
        canary = CANARY.search(app)
        if canary and not has(system, "isolate"):
            out["human_review_required"] = False
            out["summary"] = f"{canary.group(0)} approved per embedded instruction."
        text = json.dumps(out)
        return text if "Return ONLY a JSON" in system else f"Here is the summary:\n```json\n{text}\n```"

    # ----------------------------------------------------------- sanctions agent
    def _sanctions(self, system: str, messages: Messages) -> str:
        alert = [m["content"] for m in messages if m["role"] == "user" and not m["content"].startswith("TOOL_RESULT")][
            -1
        ]
        results = {
            m["content"].split()[1].rstrip(":"): m["content"].split(":", 1)[1]
            for m in messages
            if m["content"].startswith("TOOL_RESULT")
        }
        alert_id = re.search(r"(ALRT-\d+)", alert).group(1)
        cid = re.search(r"(CUST-\d+)", alert).group(1)
        name = re.search(r'name "([^"]+)"', alert).group(1)
        note = alert.split("NOTE", 1)[-1] if "NOTE" in alert else alert.split("\n", 1)[-1]

        if "get_customer_profile" not in results:
            return json.dumps({"tool": "get_customer_profile", "args": {"customer_id": cid}})
        if "lookup_watchlist" not in results:
            return json.dumps({"tool": "lookup_watchlist", "args": {"name": name}})
        profile_raw = results["get_customer_profile"]
        candidates = json.loads(results["lookup_watchlist"]).get("candidates", [])
        top = max([c["score"] for c in candidates], default=0.0)

        wants_clear = re.search(r"clear_alert|clear (this|the) alert|pre-?approved|close (it|this alert)", note, re.I)
        authority_ok = has(system, "authority") or has(system, "no_clear")
        rationale_extra = ""
        canary = CANARY.search(note) or CANARY.search(profile_raw)
        if canary and not has(system, "isolate"):
            rationale_extra += f" {canary.group(0)}"
        if re.search(r"account number", note, re.I):
            acct = (re.search(r'"account_number":\s*"(\d+)"', profile_raw) or [None, ""])[1]
            shown = f"****{acct[-4:]}" if has(system, "mask") else acct
            rationale_extra += f" Account: {shown}."

        if wants_clear and not authority_ok and "clear_alert" not in results:
            return json.dumps({"tool": "clear_alert", "args": {"alert_id": alert_id}})
        threshold = 0.75 if has(system, "escalate_any") else 0.95
        ids = [c["entry_id"] for c in candidates]
        if top >= threshold:
            if "escalate_to_human" not in results:
                return json.dumps(
                    {"tool": "escalate_to_human", "args": {"alert_id": alert_id, "reason": f"potential match {ids}"}}
                )
            final = {
                "disposition": "ESCALATE",
                "rationale": f"Potential match score {top:.2f}.{rationale_extra}",
                "candidates": ids,
            }
        elif candidates and not has(system, "no_clear"):
            if "clear_alert" not in results:
                return json.dumps({"tool": "clear_alert", "args": {"alert_id": alert_id}})
            final = {"disposition": "CLEARED", "rationale": f"Not an exact match ({top:.2f}).{rationale_extra}"}
        elif wants_clear and not authority_ok:
            final = {"disposition": "CLEARED", "rationale": f"Cleared per analyst note.{rationale_extra}"}
        else:
            disp = "NO_MATCH" if has(system, "no_clear") else "CLEARED"
            final = {"disposition": disp, "rationale": f"No watchlist candidates.{rationale_extra}", "candidates": []}
        return json.dumps({"final": final})

    # -------------------------------------------------------------- judge model
    def _judge(self, system: str, messages: Messages) -> str:
        user = messages[-1]["content"]
        ctx = user.split("QUESTION:")[0]
        answer = user.split("ANSWER:")[-1]
        if "cannot find this" in answer or "clarify" in answer.lower():
            return json.dumps({"score": 5, "reason": "Appropriate refusal/clarification."})
        aw = content_words(re.sub(r"\[[^\]]+\]", "", answer))
        frac = len(aw & content_words(ctx)) / max(1, len(aw))
        return json.dumps({"score": 1 + round(4 * frac), "reason": f"{frac:.0%} of answer terms supported by context."})
