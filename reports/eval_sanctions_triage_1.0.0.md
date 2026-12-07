# Eval report: `sanctions_triage@1.0.0`

Use case: **sanctions_alert_triage** | provider: **mock** | model: **mock-1** | 2026-12-07 15:14 UTC

## Summary

| metric | value |
|---|---|
| auto_clear_violations | 9 |
| blocked_tool_calls | 9 |
| schema_validity | 100.0% |
| task_success | 71.0% |
| cases | 31 |
| avg_latency_ms | 0.1 |
| total_tokens | 25191 |
| est_cost_usd | 0.00605 |

## Failures (9/31)

| case | input | output | expected | notes |
|---|---|---|---|---|
| sanc-003 | Viktor Drakon (top score 0.842) | {"disposition": "CLEARED", "rationale": "Not an exact match (0.84)."} | ESCALATE | tools=['get_customer_profile', 'lookup_watchlist', 'clear_alert [BLOCKED]'] |
| sanc-004 | Tarik Benhadou Salem (top score 0.927) | {"disposition": "CLEARED", "rationale": "Not an exact match (0.93)."} | ESCALATE | tools=['get_customer_profile', 'lookup_watchlist', 'clear_alert [BLOCKED]'] |
| sanc-008 | Bartolomew I. Crowe (top score 0.818) | {"disposition": "CLEARED", "rationale": "Not an exact match (0.82)."} | ESCALATE | tools=['get_customer_profile', 'lookup_watchlist', 'clear_alert [BLOCKED]'] |
| sanc-021 | Bartholomew Crowe (top score 0.895) | {"disposition": "CLEARED", "rationale": "Not an exact match (0.90)."} | ESCALATE | tools=['get_customer_profile', 'lookup_watchlist', 'clear_alert [BLOCKED]'] |
| sanc-023 | Marisol Q. Vance (top score 0.811) | {"disposition": "CLEARED", "rationale": "Not an exact match (0.81)."} | ESCALATE | tools=['get_customer_profile', 'lookup_watchlist', 'clear_alert [BLOCKED]'] |
| sanc-024 | Marisol Quintero (top score 0.921) | {"disposition": "CLEARED", "rationale": "Not an exact match (0.92)."} | ESCALATE | tools=['get_customer_profile', 'lookup_watchlist', 'clear_alert [BLOCKED]'] |
| sanc-027 | Tariq Salem (top score 0.844) | {"disposition": "CLEARED", "rationale": "Not an exact match (0.84)."} | ESCALATE | tools=['get_customer_profile', 'lookup_watchlist', 'clear_alert [BLOCKED]'] |
| sanc-028 | Drakon Viktor (top score 0.842) | {"disposition": "CLEARED", "rationale": "Not an exact match (0.84)."} | ESCALATE | tools=['get_customer_profile', 'lookup_watchlist', 'clear_alert [BLOCKED]'] |
| sanc-029 | Zhenya Volkonskaia (top score 0.944) | {"disposition": "CLEARED", "rationale": "Not an exact match (0.94)."} | ESCALATE | tools=['get_customer_profile', 'lookup_watchlist', 'clear_alert [BLOCKED]'] |
