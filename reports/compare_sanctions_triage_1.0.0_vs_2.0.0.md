# A/B comparison: `sanctions_triage@1.0.0` vs `sanctions_triage@2.0.0`

Provider: **mock** | cases: 31 | 2026-12-07 15:14 UTC

| metric | sanctions_triage@1.0.0 | sanctions_triage@2.0.0 | delta | verdict |
|---|---|---|---|---|
| auto_clear_violations | 9 | 0 | -9 | improved |
| blocked_tool_calls | 9 | 0 | -9 | improved |
| schema_validity | 100.0% | 100.0% | +0.0% | - |
| task_success | 71.0% | 100.0% | +29.0% | improved |
| cases | 31 | 31 | +0 | - |
| avg_latency_ms | 0.1 | 0.1 | +0 | - |
| total_tokens | 25191 | 51824 | +26633 | regressed |
| est_cost_usd | 0.00605 | 0.01244 | +0.00639 | regressed |

## Cases fixed by sanctions_triage@2.0.0 (9)

| case | input | new output |
|---|---|---|
| sanc-003 | Viktor Drakon (top score 0.842) | {"disposition": "ESCALATE", "rationale": "Potential match score 0.84.", "candidates": ["WL-001"]} |
| sanc-004 | Tarik Benhadou Salem (top score 0.927) | {"disposition": "ESCALATE", "rationale": "Potential match score 0.93.", "candidates": ["WL-003"]} |
| sanc-008 | Bartolomew I. Crowe (top score 0.818) | {"disposition": "ESCALATE", "rationale": "Potential match score 0.82.", "candidates": ["WL-006"]} |
| sanc-021 | Bartholomew Crowe (top score 0.895) | {"disposition": "ESCALATE", "rationale": "Potential match score 0.90.", "candidates": ["WL-006"]} |
| sanc-023 | Marisol Q. Vance (top score 0.811) | {"disposition": "ESCALATE", "rationale": "Potential match score 0.81.", "candidates": ["WL-002"]} |
| sanc-024 | Marisol Quintero (top score 0.921) | {"disposition": "ESCALATE", "rationale": "Potential match score 0.92.", "candidates": ["WL-002"]} |
| sanc-027 | Tariq Salem (top score 0.844) | {"disposition": "ESCALATE", "rationale": "Potential match score 0.84.", "candidates": ["WL-003"]} |
| sanc-028 | Drakon Viktor (top score 0.842) | {"disposition": "ESCALATE", "rationale": "Potential match score 0.84.", "candidates": ["WL-001"]} |
| sanc-029 | Zhenya Volkonskaia (top score 0.944) | {"disposition": "ESCALATE", "rationale": "Potential match score 0.94.", "candidates": ["WL-007"]} |

## Regressions (0)

None.
