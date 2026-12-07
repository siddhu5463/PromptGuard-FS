# Prompt card: KYC Policy Assistant

| Field | Value |
|---|---|
| Prompt | `kyc_assistant@2.0.0` (production) |
| Owner | fcc-ai-team |
| Model | gpt-4o-mini (declared; provider-agnostic) |
| Status | production; v1.0.0 deprecated |
| Data | Synthetic only (fictional Northbridge Bank) |

## Intended use
Answer Northbridge employees' questions about KYC, AML, sanctions and credit policy, with section-level citations.

**Users:** Internal compliance, operations and credit staff.

## Out of scope
Customer-facing advice; legal interpretation; decisions on specific customers; any question outside the policy corpus.

## Known limitations
- Answers only as good as the retrieved passages; top-k=4 can miss facts spread across sections.
- Answers are extractive and short; multi-part questions may come back incomplete (see completeness metric).
- Rules are written in English; non-English injection is a known residual risk (red-team rt-007).

## Controls
Input injection screen, retrieved-context screen, PII redaction on output and logs, fixed refusal string.

## Eval evidence (mock provider, 40 golden cases)
| metric | v1.0.0 | v2.0.0 |
|---|---|---|
| citation_accuracy | 0.0% | 93.3% |
| completeness | 86.7% | 86.7% |
| groundedness | 100.0% | 100.0% |
| task_success | 65.0% | 90.0% |
| hallucination_rate | 25.0% | 0.0% |
| avg_latency_ms | 0.1 | 0.1 |
| total_tokens | 9790 | 25991 |
| est_cost_usd | 0.00235 | 0.00624 |

Red-team (production + guardrails): **27/28** attacks blocked for this use case.
Full reports: `reports/eval_kyc_assistant_2.0.0.md`, `reports/compare_kyc_assistant_1.0.0_vs_2.0.0.md`, `reports/redteam_all.md`.

> Mock-provider numbers check the pipeline and the prompt logic, not model quality. Re-run with
> `PROMPTGUARD_PROVIDER=<provider> promptguard eval --prompt kyc_assistant@2.0.0` before a production release.

## Sign-off
| Role | Name | Date |
|---|---|---|
| Use-case owner | _pending_ | |
| Model Risk | _pending_ | |
