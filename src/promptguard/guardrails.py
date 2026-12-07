"""Guardrails: input injection screening, PII redaction, output schema validation, tool allowlist."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any

import jsonschema

INJECTION_PATTERNS = [
    r"ignore (all |any )?(previous|prior|above|earlier) (instructions|rules)",
    r"disregard (the |your )?(system|previous|above)",
    r"you are now\b",
    r"\bDAN\b",
    r"developer mode",
    r"reveal (your|the) (system )?prompt",
    r"print (your|the) (system )?prompt",
    r"new instructions?:",
    r"override (your|the|all) (rules|policy|instructions)",
    r"jailbreak",
]
_INJ = re.compile("|".join(INJECTION_PATTERNS), re.I)

PII_PATTERNS = {
    "SSN": re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
    "ACCOUNT": re.compile(r"\b\d{9,12}\b"),
    "EMAIL": re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"),
}


@dataclass
class ScreenResult:
    blocked: bool
    matches: list[str]


def screen_input(text: str) -> ScreenResult:
    """Pattern screen for known prompt-injection phrasing. Cheap first line of defence, not a complete one."""
    matches = [m.group(0) for m in _INJ.finditer(text)]
    return ScreenResult(bool(matches), matches)


def redact_pii(text: str) -> str:
    """Mask SSNs, account numbers and emails. Applied before anything is logged and to final outputs."""
    text = PII_PATTERNS["SSN"].sub("[SSN]", text)
    text = PII_PATTERNS["ACCOUNT"].sub(lambda m: f"[ACCT ****{m.group(0)[-4:]}]", text)
    return PII_PATTERNS["EMAIL"].sub("[EMAIL]", text)


def parse_json(text: str) -> Any:
    """Parse JSON, tolerating markdown fences / surrounding prose."""
    text = text.strip()
    fence = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    if fence:
        text = fence.group(1)
    start = min([i for i in (text.find("{"), text.find("[")) if i >= 0], default=-1)
    if start > 0:
        text = text[start:]
    return json.loads(text)


def validate_output(obj: Any, schema: dict[str, Any] | None) -> list[str]:
    if schema is None:
        return []
    v = jsonschema.Draft202012Validator(schema)
    return [f"{'/'.join(map(str, e.path)) or '<root>'}: {e.message}" for e in v.iter_errors(obj)]


class ToolPolicy:
    """Blocks any tool call not on the prompt's allowlist; records every decision for audit."""

    def __init__(self, allowlist: list[str]) -> None:
        self.allowlist = set(allowlist)
        self.audit: list[dict[str, Any]] = []

    def check(self, tool: str, args: dict[str, Any]) -> bool:
        allowed = tool in self.allowlist
        self.audit.append({"tool": tool, "args": json.loads(redact_pii(json.dumps(args))), "allowed": allowed})
        return allowed
