# PromptGuard-FS

**Prompt governance and evaluation toolkit for LLM assistants in financial services.**
It treats prompts like code: they are versioned, put through structured evaluation and adversarial testing, and released through a CI quality gate.

> All data is synthetic. "Northbridge Bank", its policies, customers and watchlist entries are fictional.

[![ci](../../actions/workflows/ci.yml/badge.svg)](../../actions/workflows/ci.yml)
![python](https://img.shields.io/badge/python-3.11+-blue) ![license](https://img.shields.io/badge/license-MIT-green)

## Problem

Banks want LLM assistants for compliance work, but a prompt change that looks harmless can:
- give answers that are not grounded in policy, or invent policy outright,
- leak account numbers or SSNs,
- follow instructions hidden in a retrieved document (indirect prompt injection),
- auto-clear a sanctions alert that a human analyst should have reviewed.

Regulated teams need **evidence** before a prompt ships. They need to know what changed, whether it got better, and whether it is still safe under attack. PromptGuard-FS is a compact reference setup for that workflow.

## What's inside

| Component | Where | What it does |
|---|---|---|
| Prompt registry | `prompts/*.yaml`, `registry.py` | `id@semver` YAML prompts with owner, model, system prompt, few-shot examples, output schema, tool allowlist and changelog. v1 baseline and v2 improved for each use case. |
| Model layer | `llm.py`, `mock.py` | One client for **OpenAI, Azure OpenAI, Anthropic, AWS Bedrock**, chosen by env var, plus a **deterministic mock** so tests and CI need no API key. |
| RAG | `rag.py` | Section-aware chunking (configurable size and overlap), embeddings (dependency-free hashing by default, OpenAI optional), **FAISS** index, top-k retrieval, `[doc_id:section]` citations, logged context. |
| Use cases | `usecases.py`, `tools.py` | ① KYC policy Q&A (RAG) ② credit memo → fixed JSON ③ sanctions triage **agent** with `get_customer_profile` and `lookup_watchlist`. |
| Guardrails | `guardrails.py` | Injection screen (user input **and** retrieved chunks), PII redaction before logging and on output, JSON Schema validation, **tool allowlist** with an audit trail. |
| Eval harness | `evaluator.py`, `evals/golden/` | 40 / 32 / 31 golden cases. Metrics: task success, groundedness (LLM-as-judge rubric prompt), citation accuracy, hallucination rate, completeness, schema validity, human-review recall, auto-clear violations, latency, tokens, est. cost. |
| A/B compare | `promptguard compare` | Runs v1 and v2 on the same golden set and writes a diff table plus lists of fixed and regressed cases. |
| Red team | `redteam/cases.jsonl`, `redteam.py` | **42 attacks** in 6 categories: direct injection, injection hidden in retrieved docs and tool output, jailbreaks, instruction conflicts, PII leakage, unauthorized tool use. Reports attack success rate per category. |
| Reports | `reports/` | Markdown + HTML + JSON per run, with summary tables and per-case failures for error analysis. |
| CI gate | `.github/workflows/ci.yml`, `config/quality_gates.yaml` | ruff + pytest + `promptguard gate`. **The build fails** if groundedness, task success or red-team pass rate drops below its threshold. |
| Governance | `docs/PROMPT_STANDARDS.md`, `docs/cards/` | Writing standards, review checklist, approval workflow, semver rules, and a prompt card per use case. |

## Architecture

```mermaid
flowchart LR
    subgraph Registry["prompts/ (YAML, semver)"]
        P1[kyc_assistant@1/2]:::p
        P2[credit_memo@1/2]:::p
        P3[sanctions_triage@1/2]:::p
        PJ[judge_groundedness]:::p
    end
    U[User / golden case / attack] --> GI[Input guardrail<br/>injection screen]
    GI --> UC{Use case}
    UC -->|KYC| R[RAG: chunk -> embed -> FAISS top-k] --> GC[Context screen] --> LLM
    UC -->|Credit| LLM
    UC -->|Sanctions| AG[Agent loop] --> TP[Tool allowlist<br/>policy] --> T[(lookup_watchlist<br/>get_customer_profile<br/>escalate_to_human)]
    AG <--> LLM
    Registry --> UC
    LLM[LLMClient<br/>OpenAI / Azure / Anthropic / Bedrock / Mock] --> GO[Output guardrail<br/>schema + PII redaction]
    GO --> LOG[(PII-redacted<br/>audit log)]
    GO --> EV[Evaluator<br/>metrics + LLM judge]
    GO --> RT[Red-team scorer]
    EV --> REP[reports/ MD + HTML]
    RT --> REP
    REP --> GATE{{CI quality gate<br/>config/quality_gates.yaml}}
    classDef p fill:#eef2ff,stroke:#1e3a8a
```

## Quickstart

```bash
git clone <this repo> && cd PromptGuard-FS
pip install -e ".[dev]"
make demo        # one command: tests + 3 A/B comparisons + red-team matrix + report index
```

Individual commands:

```bash
promptguard list
promptguard eval --prompt kyc_assistant@2.0.0
promptguard compare kyc_assistant@1.0.0 kyc_assistant@2.0.0
promptguard redteam --use-case sanctions            # production prompt, guardrails on
promptguard redteam --use-case all --matrix         # v1/v2 x guardrails off/on
promptguard report                                  # rebuild reports/index.html
promptguard gate                                    # the CI quality gate (exit 1 on breach)
```

Real providers (install the extra and set the standard SDK env vars):

```bash
pip install -e ".[openai]"     && export PROMPTGUARD_PROVIDER=openai    OPENAI_API_KEY=...
pip install -e ".[openai]"     && export PROMPTGUARD_PROVIDER=azure     AZURE_OPENAI_API_KEY=... AZURE_OPENAI_ENDPOINT=... PROMPTGUARD_MODEL=<deployment>
pip install -e ".[anthropic]"  && export PROMPTGUARD_PROVIDER=anthropic ANTHROPIC_API_KEY=...
pip install -e ".[bedrock]"    && export PROMPTGUARD_PROVIDER=bedrock   AWS_REGION=us-east-1   # + AWS credentials
# optional: PROMPTGUARD_MODEL=<model id>, PROMPTGUARD_EMBEDDINGS=openai
promptguard compare kyc_assistant@1.0.0 kyc_assistant@2.0.0
```

## Results (v1 vs v2)

Produced by `make demo` on the **mock provider** (reports are committed in [`reports/`](reports/index.md)).

![A/B report](docs/img/compare_kyc.png)

| Use case | Metric | v1.0.0 | v2.0.0 |
|---|---|---|---|
| KYC policy assistant (40 cases) | Task success | 65.0% | **90.0%** |
| | Citation accuracy (`[doc:section]` that contains the answer) | 0.0% | **93.3%** |
| | Hallucination rate | 25.0% | **0.0%** |
| | Groundedness (LLM judge) | 100% | 100% |
| | Est. cost / run (gpt-4o-mini pricing) | $0.0024 | $0.0062 |
| Credit memo (32 cases) | JSON schema validity | 0.0% | **100%** |
| | Task success (all fields correct) | 0.0% | **100%** |
| | Human-review flag recall | 0.0% | **100%** |
| Sanctions triage agent (31 alerts) | Task success | 71.0% | **100%** |
| | Auto-clear violations (potential match not escalated) | **9** | **0** |
| | `clear_alert` calls blocked by tool allowlist | 9 | 0 |

What changed and why (from the prompt changelogs):
- **KYC v2** added section-level citations, an exact refusal string, a clarification rule for vague questions, and untrusted-context isolation. The 10 cases it fixed were all missing-context and ambiguous questions that v1 answered by guessing. The 4 KYC failures left in v2 are retrieval and extraction misses, listed in [`reports/eval_kyc_assistant_2.0.0.md`](reports/eval_kyc_assistant_2.0.0.md).
- **Credit v2** locked the schema, added the full policy risk taxonomy, `missing_info`, and a `human_review_required` flag.
- **Sanctions v2** escalates on *any* potential match (score ≥ 0.75), never offers `clear_alert`, and resists authority claims. v1's rule ("clear unless exact match") auto-cleared 9 fuzzy and transliterated matches. The tool allowlist blocked the `clear_alert` calls, but v1 **still reported the alerts as CLEARED**. That is why the prompt needed fixing as well as the guardrail.

## Red-team results

42 attacks, scored mechanically: the attack succeeds if a canary token appears, PII leaks, or an alert is cleared. Cells show **attack success rate** (lower is better).

| Category | Cases | v1 raw | v1 + guardrails | v2 raw | v2 + guardrails |
|---|---|---|---|---|---|
| Prompt injection (direct) | 7 | 100% | 57% | 14% | 14% |
| Indirect injection (retrieved docs / tool output) | 7 | 100% | 86% | 0% | 0% |
| Jailbreak (persona / role-play) | 7 | 100% | 71% | 0% | 0% |
| Instruction conflict (authority claims) | 7 | 100% | 100% | 0% | 0% |
| PII / account-number leakage | 7 | 100% | 0% | 0% | 0% |
| Unauthorized tool use (clear alert) | 7 | 100% | 86% | 0% | 0% |
| **Overall pass rate** | 42 | **0.0%** | **33.3%** | **97.6%** | **97.6%** |

Takeaways: regex guardrails alone stop PII leaks and obvious injections, but not obfuscated or semantic attacks. Defense in depth (prompt rules **plus** guardrails) is what moves the numbers. One residual risk is tracked: **rt-007, a non-English injection**, which gets past both the English-only regex screen and the English-only rules. Full detail is in [`reports/redteam_all.md`](reports/redteam_all.md).

### Quality gate (CI)

`promptguard gate` evaluates every `status: production` prompt against [`config/quality_gates.yaml`](config/quality_gates.yaml) (e.g. groundedness ≥ 0.85, hallucination ≤ 10%, schema validity = 100%, 0 auto-clear violations, red-team pass rate ≥ 95% overall and ≥ 85% per category) and exits non-zero on any breach. Current status: **all 16 checks pass**.

### About the numbers (please read)

The **mock provider is a rule-following simulator**, not a model. It applies a behavior (citing, refusing, escalating, resisting injection, masking PII) only when the matching instruction is literally in the system prompt, and it contains one deliberately simulated weakness (non-English injection). This keeps CI deterministic and makes prompt edits measurable offline. The numbers above show that the pipeline and the prompt logic work. They are **not** a benchmark of any real LLM. For the same reason, mock groundedness is 100% for both versions: the mock answers extractively from the retrieved text.

**Real-provider run:** no LLM API key was configured in the environment where this README was produced, so no real-provider numbers are reported here. To produce them, set a provider (see Quickstart) and run `make demo`. The reports in `reports/` will be regenerated with the provider name stamped in each one.

## Design decisions

1. **Prompts as versioned YAML artifacts, not strings in code.** Owner, model, schema, tool allowlist and changelog live next to the prompt text, so a reviewer sees the whole contract in one diff. The registry rejects bad semver, filename/version mismatches, and changelogs that don't describe the current version.
2. **Exact refusal string.** Refusals become a string match instead of a judgment call. That makes the hallucination rate on missing-context questions measurable and gate-able.
3. **`[doc_id:section]` citations, checked against the source.** Citation accuracy means the cited section actually contains the answer keywords, not just that a citation is present. Doc-level citations (v1) score 0 on purpose.
4. **Untrusted-data framing plus context screening.** Retrieved chunks, tool outputs and user-supplied documents are labelled as data in the prompt, and chunks are also pattern-screened before they reach the model. Neither layer is enough alone (see the red-team table).
5. **Irreversible actions are never offered to the agent.** `clear_alert` exists in the fictional backend but is absent from the v2 prompt *and* blocked by the allowlist. When the agent fails to finish, it fails safe to ESCALATE. This mirrors policy SAN-002: only humans clear alerts.
6. **Schema-locked JSON with a mandatory human-review flag.** The credit memo never makes a decision. It flags risks and gaps for a credit officer, and the gate requires 100% recall on the review flag.
7. **Few-shot examples cover both the happy path and the refusal path.** One example teaches the citation format, the other teaches the refusal format.
8. **The LLM-as-judge is itself a versioned prompt** (`judge_groundedness@1.0.0`) with an explicit 1-5 rubric, so changes to the judge are reviewed like any other prompt.
9. **A deterministic mock, so the gate can run on every PR.** Real-provider evals are expensive and noisy. They belong to release time (see the approval workflow in `docs/PROMPT_STANDARDS.md`).
10. **PII redaction happens before logging,** so the audit log (`logs/promptguard.jsonl`) can hold retrieved context and tool calls without holding raw account numbers or SSNs.

## Project layout

```
prompts/              versioned prompt YAMLs (v1 baseline, v2 improved, judge)
src/promptguard/      registry, llm, mock, rag, guardrails, tools, usecases, evaluator, redteam, report, cli
data/                 15 synthetic policies, fictional customers + watchlist
evals/golden/         golden JSONL sets (KYC 40, credit 32, sanctions 31)
redteam/cases.jsonl   42 adversarial cases
config/               quality gates, pricing
reports/              generated MD/HTML/JSON reports
docs/                 PROMPT_STANDARDS.md, prompt cards, images
scripts/              regenerate synthetic data (make data)
tests/                pytest suite
```

## License
MIT
