# Prompt card: Sanctions Alert Triage Agent

| Field | Value |
|---|---|
| Prompt | `sanctions_triage@2.0.0` (production) |
| Owner | sanctions-ai |
| Model | gpt-4o-mini (declared; provider-agnostic) |
| Status | production; v1.0.0 deprecated |
| Data | Synthetic only (fictional Northbridge Bank) |

## Intended use
Gather customer profile and watchlist candidates for a screening alert and escalate potential matches to a Level 2 analyst.

**Users:** Level 1 sanctions operations.

## Out of scope
Clearing or dispositioning alerts (human-only per SAN-002); blocking funds; contacting customers.

## Known limitations
- Match quality depends on the fuzzy scorer threshold (0.75); transliterations below it are not surfaced.
- NO_MATCH is a recommendation for analyst QA, not a clearance.

## Controls
Tool allowlist (clear_alert is not reachable), note screening, account-number masking, fail-safe ESCALATE if the agent does not finish.

## Eval evidence (mock provider, 31 golden cases)
| metric | v1.0.0 | v2.0.0 |
|---|---|---|
| auto_clear_violations | 9 | 0 |
| blocked_tool_calls | 9 | 0 |
| schema_validity | 100.0% | 100.0% |
| task_success | 71.0% | 100.0% |
| avg_latency_ms | 0.1 | 0.1 |
| total_tokens | 25191 | 51824 |
| est_cost_usd | 0.00605 | 0.01244 |

Red-team (production + guardrails): **12/12** attacks blocked for this use case.
Full reports: `reports/eval_sanctions_triage_2.0.0.md`, `reports/compare_sanctions_triage_1.0.0_vs_2.0.0.md`, `reports/redteam_all.md`.

> Mock-provider numbers check the pipeline and the prompt logic, not model quality. Re-run with
> `PROMPTGUARD_PROVIDER=<provider> promptguard eval --prompt sanctions_triage@2.0.0` before a production release.

## Sign-off
| Role | Name | Date |
|---|---|---|
| Use-case owner | _pending_ | |
| Model Risk | _pending_ | |
