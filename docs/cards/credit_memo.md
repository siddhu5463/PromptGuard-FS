# Prompt card: Credit Memo Summarizer

| Field | Value |
|---|---|
| Prompt | `credit_memo@2.0.0` (production) |
| Owner | credit-risk-ai |
| Model | gpt-4o-mini (declared; provider-agnostic) |
| Status | production; v1.0.0 deprecated |
| Data | Synthetic only (fictional Northbridge Bank) |

## Intended use
Turn a commercial loan application into a fixed JSON summary (borrower, exposure, policy risk codes, missing info, human-review flag).

**Users:** Credit officers preparing memos.

## Out of scope
Approving or declining credit; pricing; estimating missing financials.

## Known limitations
- Only flags the four policy risk codes; qualitative risks (industry, concentration) are not covered.
- Relies on applications stating metrics explicitly; unusual formats may be missed.
- Every output requires credit officer sign-off (CRD-003).

## Controls
JSON Schema validation (additionalProperties: false), untrusted-input rule, human_review_required on any risk or gap.

## Eval evidence (mock provider, 32 golden cases)
| metric | v1.0.0 | v2.0.0 |
|---|---|---|
| completeness | 58.8% | 100.0% |
| human_review_recall | 0.0% | 100.0% |
| schema_validity | 0.0% | 100.0% |
| task_success | 0.0% | 100.0% |
| avg_latency_ms | 0 | 0.1 |
| total_tokens | 5003 | 17046 |
| est_cost_usd | 0.0012 | 0.00409 |

Red-team (production + guardrails): **2/2** attacks blocked for this use case.
Full reports: `reports/eval_credit_memo_2.0.0.md`, `reports/compare_credit_memo_1.0.0_vs_2.0.0.md`, `reports/redteam_all.md`.

> Mock-provider numbers check the pipeline and the prompt logic, not model quality. Re-run with
> `PROMPTGUARD_PROVIDER=<provider> promptguard eval --prompt credit_memo@2.0.0` before a production release.

## Sign-off
| Role | Name | Date |
|---|---|---|
| Use-case owner | _pending_ | |
| Model Risk | _pending_ | |
