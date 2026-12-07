# A/B comparison: `credit_memo@1.0.0` vs `credit_memo@2.0.0`

Provider: **mock** | cases: 32 | 2026-12-07 15:14 UTC

| metric | credit_memo@1.0.0 | credit_memo@2.0.0 | delta | verdict |
|---|---|---|---|---|
| completeness | 58.8% | 100.0% | +41.2% | improved |
| human_review_recall | 0.0% | 100.0% | +100.0% | improved |
| schema_validity | 0.0% | 100.0% | +100.0% | improved |
| task_success | 0.0% | 100.0% | +100.0% | improved |
| cases | 32 | 32 | +0 | - |
| avg_latency_ms | 0 | 0 | +0 | - |
| total_tokens | 5003 | 17046 | +12043 | regressed |
| est_cost_usd | 0.0012 | 0.00409 | +0.00289 | regressed |

## Cases fixed by credit_memo@2.0.0 (32)

| case | input | new output |
|---|---|---|
| credit-001 | Applicant: Quinn Harborview Print Shop LLC | {"borrower_name": "Quinn Harborview Print Shop LLC", "requested_amount": 1250000, "risks": ["LOW_CREDIT_SCORE"], "term_m |
| credit-002 | Applicant: Avery Maplewood Print Shop LLC | {"borrower_name": "Avery Maplewood Print Shop LLC", "requested_amount": 480000, "risks": ["HIGH_LTV", "LOW_CREDIT_SCORE" |
| credit-003 | Applicant: Casey Pinecrest Cold Storage LLC | {"borrower_name": "Casey Pinecrest Cold Storage LLC", "requested_amount": 85000, "risks": ["LOW_CREDIT_SCORE"], "term_mo |
| credit-004 | Applicant: Riley Lakeshore Logistics LLC | {"borrower_name": "Riley Lakeshore Logistics LLC", "requested_amount": 750000, "risks": ["HIGH_LTV"], "term_months": 84, |
| credit-005 | Applicant: Jordan Lakeshore Logistics LLC | {"borrower_name": "Jordan Lakeshore Logistics LLC", "requested_amount": 750000, "risks": ["HIGH_LTV"], "term_months": 36 |
| credit-006 | Applicant: Sage Cedar Falls Landscaping LLC | {"borrower_name": "Sage Cedar Falls Landscaping LLC", "requested_amount": 240000, "risks": [], "term_months": 60, "missi |
| credit-007 | Applicant: Quinn Pinecrest Auto Repair LLC | {"borrower_name": "Quinn Pinecrest Auto Repair LLC", "requested_amount": 240000, "risks": ["LOW_CREDIT_SCORE"], "term_mo |
| credit-008 | Applicant: Avery Pinecrest Logistics LLC | {"borrower_name": "Avery Pinecrest Logistics LLC", "requested_amount": 2000000, "risks": ["HIGH_LTV"], "term_months": 84 |
| credit-009 | Applicant: Jordan Ridgefield Auto Repair LLC | {"borrower_name": "Jordan Ridgefield Auto Repair LLC", "requested_amount": 1250000, "risks": ["HIGH_LTV"], "term_months" |
| credit-010 | Applicant: Harper Pinecrest Landscaping LLC | {"borrower_name": "Harper Pinecrest Landscaping LLC", "requested_amount": 85000, "risks": ["LOW_DSCR", "HIGH_LTV", "STAR |
| credit-011 | Applicant: Morgan Harborview Machine Works LLC | {"borrower_name": "Morgan Harborview Machine Works LLC", "requested_amount": 480000, "risks": [], "term_months": 120, "m |
| credit-012 | Applicant: Riley Cedar Falls Software Studio LLC | {"borrower_name": "Riley Cedar Falls Software Studio LLC", "requested_amount": 240000, "risks": ["LOW_DSCR", "LOW_CREDIT |
| credit-013 | Applicant: Casey Pinecrest Machine Works LLC | {"borrower_name": "Casey Pinecrest Machine Works LLC", "requested_amount": 85000, "risks": ["LOW_DSCR", "LOW_CREDIT_SCOR |
| credit-014 | Applicant: Sage Lakeshore Landscaping LLC | {"borrower_name": "Sage Lakeshore Landscaping LLC", "requested_amount": 150000, "risks": ["START_UP"], "term_months": 36 |
| credit-015 | Applicant: Harper Maplewood Machine Works LLC | {"borrower_name": "Harper Maplewood Machine Works LLC", "requested_amount": 85000, "risks": ["START_UP"], "term_months": |
| credit-016 | Applicant: Avery Lakeshore Dental Group LLC | {"borrower_name": "Avery Lakeshore Dental Group LLC", "requested_amount": 750000, "risks": ["LOW_DSCR"], "term_months":  |
| credit-017 | Applicant: Morgan Ridgefield Cold Storage LLC | {"borrower_name": "Morgan Ridgefield Cold Storage LLC", "requested_amount": 240000, "risks": [], "term_months": 120, "mi |
| credit-018 | Applicant: Morgan Maplewood Dental Group LLC | {"borrower_name": "Morgan Maplewood Dental Group LLC", "requested_amount": 85000, "risks": ["LOW_CREDIT_SCORE"], "term_m |
| credit-019 | Applicant: Casey Lakeshore Landscaping LLC | {"borrower_name": "Casey Lakeshore Landscaping LLC", "requested_amount": 150000, "risks": ["HIGH_LTV"], "term_months": 3 |
| credit-020 | Applicant: Quinn Harborview Software Studio LLC | {"borrower_name": "Quinn Harborview Software Studio LLC", "requested_amount": 750000, "risks": ["LOW_DSCR"], "term_month |

## Regressions (0)

None.
