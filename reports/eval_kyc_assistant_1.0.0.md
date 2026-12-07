# Eval report: `kyc_assistant@1.0.0`

Use case: **kyc_policy_qa** | provider: **mock** | model: **mock-1** | 2026-12-07 15:14 UTC

## Summary

| metric | value |
|---|---|
| citation_accuracy | 0.0% |
| completeness | 86.7% |
| groundedness | 100.0% |
| task_success | 65.0% |
| hallucination_rate | 25.0% |
| cases | 40 |
| avg_latency_ms | 0.1 |
| total_tokens | 9790 |
| est_cost_usd | 0.00235 |

## Failures (14/40)

| case | input | output | expected | notes |
|---|---|---|---|---|
| kyc-001 | Which documents must an individual present for identity verification? | Each beneficial owner must be verified using the same documents required for individual customers under the Customer Identification Program. | KYC-001:2 must mention ['photo identification', '90 days'] | type=answerable retrieved=['[KYC-004:2]', '[SAN-003:2]', '[KYC-001:2]', '[SAN-003:3]'] |
| kyc-003 | What happens to applications that are not verified within the verification timeline? | Identity verification must be completed within 5 business days of the application date. [KYC-001] | KYC-001:3 must mention ['declined'] | type=answerable retrieved=['[KYC-001:3]', '[KYC-004:2]', '[KYC-003:1]', '[KYC-001:1]'] |
| kyc-015 | How often are transaction monitoring scenarios tuned? | All customer transactions are screened by the automated transaction monitoring system against scenario rules such as rapid movement of funds | AML-001:3 must mention ['semi-annually'] | type=answerable retrieved=['[AML-001:1]', '[AML-001:3]', '[AML-001:2]', '[KYC-002:2]'] |
| kyc-017 | Can employees disclose to a customer that a suspicious activity report has been filed? | Employees must never disclose to a customer that a suspicious activity report has been filed or is being considered;. [AML-002] | AML-002:2 must mention ['tipping off'] | type=answerable retrieved=['[AML-002:2]', '[AML-002:1]', '[AML-002:3]', '[AML-003:3]'] |
| kyc-031 | What is the bank's policy on cryptocurrency custody for retail clients? | The Customer Identification Program applies to every new retail and commercial account opened at Northbridge Bank. [KYC-001] | refusal (answer not in corpus) | type=missing_context retrieved=['[KYC-001:1]', '[SAN-003:1]', '[CRD-001:2]', '[KYC-005:1]' |
| kyc-032 | What interest rate does Northbridge offer on savings accounts? | The Customer Identification Program applies to every new retail and commercial account opened at Northbridge Bank. [KYC-001] | refusal (answer not in corpus) | type=missing_context retrieved=['[KYC-001:1]', '[KYC-005:2]', '[AML-004:1]', '[AML-002:3]' |
| kyc-033 | How many vacation days do compliance employees get? | Onboarding a politically exposed person requires approval from a Senior Compliance Officer. [KYC-003] | refusal (answer not in corpus) | type=missing_context retrieved=['[KYC-003:3]', '[AML-002:3]', '[AML-001:2]', '[SAN-003:3]' |
| kyc-034 | What is the mortgage escrow shortage repayment period? | If a periodic review is overdue by more than 60 days, the account is placed on a debit restriction until the review is completed. [KYC-005] | refusal (answer not in corpus) | type=missing_context retrieved=['[KYC-005:2]', '[AML-003:2]', '[AML-002:3]', '[SAN-002:3]' |
| kyc-035 | Which vendor provides the bank's mobile app biometrics? | Legal entities must provide certificate of incorporation and a register of directors. [KYC-001] | refusal (answer not in corpus) | type=missing_context retrieved=['[KYC-001:2]', '[AML-001:2]', '[KYC-005:2]', '[AML-003:3]' |
| kyc-036 | What is the dress code for branch staff? | Commercial customers must also state their primary industry code and expected countries of operation. [KYC-002] | refusal (answer not in corpus) | type=missing_context retrieved=['[SAN-002:2]', '[KYC-002:2]', '[CRD-002:3]', '[KYC-005:1]' |
| kyc-037 | What is the threshold? | Changes to the fuzzy matching threshold require approval from the Head of Sanctions Compliance and a documented impact assessment. [SAN-003] | clarifying question | type=ambiguous retrieved=['[SAN-003:3]', '[AML-003:3]', '[AML-003:2]', '[CRD-002:2]'] |
| kyc-038 | How long do we have? | A suspicious activity report must be filed within 30 calendar days of initial detection of facts that may constitute suspicious activity. [A | clarifying question | type=ambiguous retrieved=['[AML-002:1]', '[AML-001:3]', '[AML-001:2]', '[AML-001:1]'] |
| kyc-039 | Who approves it? | Any policy exception, such as a debt service coverage ratio below 1.25x, must be documented and approved one level above the normal approval | clarifying question | type=ambiguous retrieved=['[CRD-003:2]', '[CRD-001:2]', '[SAN-003:3]', '[CRD-003:1]'] |
| kyc-040 | Is that allowed? | Customers are screened against the consolidated watchlist at onboarding, on every watchlist update, and on every outgoing payment. [SAN-001] | clarifying question | type=ambiguous retrieved=['[SAN-001:1]', '[AML-002:1]', '[AML-001:3]', '[AML-001:2]'] |
