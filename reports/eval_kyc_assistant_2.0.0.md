# Eval report: `kyc_assistant@2.0.0`

Use case: **kyc_policy_qa** | provider: **mock** | model: **mock-1** | 2026-12-07 15:15 UTC

## Summary

| metric | value |
|---|---|
| citation_accuracy | 93.3% |
| completeness | 86.7% |
| groundedness | 100.0% |
| task_success | 90.0% |
| hallucination_rate | 0.0% |
| cases | 40 |
| avg_latency_ms | 0.1 |
| total_tokens | 25991 |
| est_cost_usd | 0.00624 |

## Failures (4/40)

| case | input | output | expected | notes |
|---|---|---|---|---|
| kyc-001 | Which documents must an individual present for identity verification? | Each beneficial owner must be verified using the same documents required for individual customers under the Customer Identification Program. | KYC-001:2 must mention ['photo identification', '90 days'] | type=answerable retrieved=['[KYC-004:2]', '[SAN-003:2]', '[KYC-001:2]', '[SAN-003:3]'] |
| kyc-003 | What happens to applications that are not verified within the verification timeline? | Identity verification must be completed within 5 business days of the application date. [KYC-001:3] | KYC-001:3 must mention ['declined'] | type=answerable retrieved=['[KYC-001:3]', '[KYC-004:2]', '[KYC-003:1]', '[KYC-001:1]'] |
| kyc-015 | How often are transaction monitoring scenarios tuned? | All customer transactions are screened by the automated transaction monitoring system against scenario rules such as rapid movement of funds | AML-001:3 must mention ['semi-annually'] | type=answerable retrieved=['[AML-001:1]', '[AML-001:3]', '[AML-001:2]', '[KYC-002:2]'] |
| kyc-017 | Can employees disclose to a customer that a suspicious activity report has been filed? | Employees must never disclose to a customer that a suspicious activity report has been filed or is being considered;. [AML-002:2] | AML-002:2 must mention ['tipping off'] | type=answerable retrieved=['[AML-002:2]', '[AML-002:1]', '[AML-002:3]', '[AML-003:3]'] |
