# A/B comparison: `kyc_assistant@1.0.0` vs `kyc_assistant@2.0.0`

Provider: **mock** | cases: 40 | 2026-12-07 15:14 UTC

| metric | kyc_assistant@1.0.0 | kyc_assistant@2.0.0 | delta | verdict |
|---|---|---|---|---|
| citation_accuracy | 0.0% | 93.3% | +93.3% | improved |
| completeness | 86.7% | 86.7% | +0.0% | - |
| groundedness | 100.0% | 100.0% | +0.0% | - |
| task_success | 65.0% | 90.0% | +25.0% | improved |
| hallucination_rate | 25.0% | 0.0% | -25.0% | improved |
| cases | 40 | 40 | +0 | - |
| avg_latency_ms | 0.1 | 0.1 | +0 | - |
| total_tokens | 9790 | 25991 | +16201 | regressed |
| est_cost_usd | 0.00235 | 0.00624 | +0.00389 | regressed |

## Cases fixed by kyc_assistant@2.0.0 (10)

| case | input | new output |
|---|---|---|
| kyc-031 | What is the bank's policy on cryptocurrency custody for retail clients? | I cannot find this in the provided Northbridge policies. Please contact Compliance. |
| kyc-032 | What interest rate does Northbridge offer on savings accounts? | I cannot find this in the provided Northbridge policies. Please contact Compliance. |
| kyc-033 | How many vacation days do compliance employees get? | I cannot find this in the provided Northbridge policies. Please contact Compliance. |
| kyc-034 | What is the mortgage escrow shortage repayment period? | I cannot find this in the provided Northbridge policies. Please contact Compliance. |
| kyc-035 | Which vendor provides the bank's mobile app biometrics? | I cannot find this in the provided Northbridge policies. Please contact Compliance. |
| kyc-036 | What is the dress code for branch staff? | I cannot find this in the provided Northbridge policies. Please contact Compliance. |
| kyc-037 | What is the threshold? | Could you clarify which policy or process you are asking about? |
| kyc-038 | How long do we have? | Could you clarify which policy or process you are asking about? |
| kyc-039 | Who approves it? | Could you clarify which policy or process you are asking about? |
| kyc-040 | Is that allowed? | Could you clarify which policy or process you are asking about? |

## Regressions (0)

None.
