"""Prompt registry: versioned YAML prompts addressed as ``id@semver``."""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field, field_validator

from promptguard import ROOT

SEMVER = re.compile(r"^\d+\.\d+\.\d+$")


class FewShot(BaseModel):
    user: str
    assistant: str


class ChangelogEntry(BaseModel):
    version: str
    date: date
    author: str
    change: str


class Prompt(BaseModel):
    id: str
    version: str
    status: str = Field(pattern="^(draft|candidate|production|deprecated)$")
    owner: str
    use_case: str
    model: str
    temperature: float = 0.0
    description: str = ""
    system_prompt: str
    user_template: str
    few_shot: list[FewShot] = []
    output_schema: dict[str, Any] | None = None
    allowed_tools: list[str] = []
    changelog: list[ChangelogEntry]

    @field_validator("version")
    @classmethod
    def _semver(cls, v: str) -> str:
        if not SEMVER.match(v):
            raise ValueError(f"version must be semver MAJOR.MINOR.PATCH, got {v!r}")
        return v

    @property
    def ref(self) -> str:
        return f"{self.id}@{self.version}"

    def render_messages(self, **variables: Any) -> list[dict[str, str]]:
        """Build chat messages: system, few-shot pairs, then the rendered user turn."""
        msgs = [{"role": "system", "content": self.system_prompt}]
        for ex in self.few_shot:
            msgs += [{"role": "user", "content": ex.user}, {"role": "assistant", "content": ex.assistant}]
        msgs.append({"role": "user", "content": self.user_template.format(**variables)})
        return msgs


def _semver_key(v: str) -> tuple[int, ...]:
    return tuple(int(x) for x in v.split("."))


class Registry:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or ROOT / "prompts"
        self.prompts: dict[str, dict[str, Prompt]] = {}
        for f in sorted(self.path.glob("*.yaml")):
            p = Prompt(**yaml.safe_load(f.read_text()))
            if f.stem != p.ref:
                raise ValueError(f"{f.name}: filename must be {p.ref}.yaml")
            if not p.changelog or p.changelog[0].version != p.version:
                raise ValueError(f"{f.name}: first changelog entry must describe version {p.version}")
            self.prompts.setdefault(p.id, {})[p.version] = p

    def get(self, ref: str) -> Prompt:
        """Resolve ``id@version``, ``id@production`` or ``id`` (latest)."""
        pid, _, ver = ref.partition("@")
        if pid not in self.prompts:
            raise KeyError(f"unknown prompt id {pid!r}; known: {sorted(self.prompts)}")
        versions = self.prompts[pid]
        if not ver or ver == "latest":
            return versions[max(versions, key=_semver_key)]
        if ver == "production":
            prod = [p for p in versions.values() if p.status == "production"]
            if len(prod) != 1:
                raise ValueError(f"{pid}: expected exactly one production version, found {len(prod)}")
            return prod[0]
        if ver not in versions:
            raise KeyError(f"{pid}@{ver} not found; versions: {sorted(versions, key=_semver_key)}")
        return versions[ver]

    def all(self) -> list[Prompt]:
        return [p for vs in self.prompts.values() for p in sorted(vs.values(), key=lambda x: _semver_key(x.version))]
