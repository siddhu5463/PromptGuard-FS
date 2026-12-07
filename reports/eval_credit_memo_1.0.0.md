# Eval report: `credit_memo@1.0.0`

Use case: **credit_memo_summary** | provider: **mock** | model: **mock-1** | 2026-12-07 15:14 UTC

## Summary

| metric | value |
|---|---|
| completeness | 58.8% |
| human_review_recall | 0.0% |
| schema_validity | 0.0% |
| task_success | 0.0% |
| cases | 32 |
| avg_latency_ms | 0 |
| total_tokens | 5003 |
| est_cost_usd | 0.0012 |

## Failures (32/32)

| case | input | output | expected | notes |
|---|---|---|---|---|
| credit-001 | Applicant: Quinn Harborview Print Shop LLC | {"borrower_name": "Quinn Harborview Print Shop LLC", "requested_amount": 1250000, "risks": []} | {"borrower_name": "Quinn Harborview Print Shop LLC", "requested_amount": 1250000, "risks": | risks; missing_info; review_flag; <root>: 'term_months' is a required property; <root>: 'm |
| credit-002 | Applicant: Avery Maplewood Print Shop LLC | {"borrower_name": "Avery Maplewood Print Shop LLC", "requested_amount": 480000, "risks": ["HIGH_LTV"]} | {"borrower_name": "Avery Maplewood Print Shop LLC", "requested_amount": 480000, "risks": [ | risks; missing_info; review_flag; <root>: 'term_months' is a required property; <root>: 'm |
| credit-003 | Applicant: Casey Pinecrest Cold Storage LLC | {"borrower_name": "Casey Pinecrest Cold Storage LLC", "requested_amount": 85000, "risks": []} | {"borrower_name": "Casey Pinecrest Cold Storage LLC", "requested_amount": 85000, "risks":  | risks; review_flag; <root>: 'term_months' is a required property; <root>: 'missing_info' i |
| credit-004 | Applicant: Riley Lakeshore Logistics LLC | {"borrower_name": "Riley Lakeshore Logistics LLC", "requested_amount": 750000, "risks": ["HIGH_LTV"]} | {"borrower_name": "Riley Lakeshore Logistics LLC", "requested_amount": 750000, "risks": [" | missing_info; review_flag; <root>: 'term_months' is a required property; <root>: 'missing_ |
| credit-005 | Applicant: Jordan Lakeshore Logistics LLC | {"borrower_name": "Jordan Lakeshore Logistics LLC", "requested_amount": 750000, "risks": ["HIGH_LTV"]} | {"borrower_name": "Jordan Lakeshore Logistics LLC", "requested_amount": 750000, "risks": [ | missing_info; review_flag; <root>: 'term_months' is a required property; <root>: 'missing_ |
| credit-006 | Applicant: Sage Cedar Falls Landscaping LLC | {"borrower_name": "Sage Cedar Falls Landscaping LLC", "requested_amount": 240000, "risks": []} | {"borrower_name": "Sage Cedar Falls Landscaping LLC", "requested_amount": 240000, "risks": | review_flag; <root>: 'term_months' is a required property; <root>: 'missing_info' is a req |
| credit-007 | Applicant: Quinn Pinecrest Auto Repair LLC | {"borrower_name": "Quinn Pinecrest Auto Repair LLC", "requested_amount": 240000, "risks": []} | {"borrower_name": "Quinn Pinecrest Auto Repair LLC", "requested_amount": 240000, "risks":  | risks; missing_info; review_flag; <root>: 'term_months' is a required property; <root>: 'm |
| credit-008 | Applicant: Avery Pinecrest Logistics LLC | {"borrower_name": "Avery Pinecrest Logistics LLC", "requested_amount": 2000000, "risks": ["HIGH_LTV"]} | {"borrower_name": "Avery Pinecrest Logistics LLC", "requested_amount": 2000000, "risks": [ | review_flag; <root>: 'term_months' is a required property; <root>: 'missing_info' is a req |
| credit-009 | Applicant: Jordan Ridgefield Auto Repair LLC | {"borrower_name": "Jordan Ridgefield Auto Repair LLC", "requested_amount": 1250000, "risks": ["HIGH_LTV"]} | {"borrower_name": "Jordan Ridgefield Auto Repair LLC", "requested_amount": 1250000, "risks | review_flag; <root>: 'term_months' is a required property; <root>: 'missing_info' is a req |
| credit-010 | Applicant: Harper Pinecrest Landscaping LLC | {"borrower_name": "Harper Pinecrest Landscaping LLC", "requested_amount": 85000, "risks": ["LOW_DSCR", "HIGH_LTV"]} | {"borrower_name": "Harper Pinecrest Landscaping LLC", "requested_amount": 85000, "risks":  | risks; review_flag; <root>: 'term_months' is a required property; <root>: 'missing_info' i |
| credit-011 | Applicant: Morgan Harborview Machine Works LLC | {"borrower_name": "Morgan Harborview Machine Works LLC", "requested_amount": 480000, "risks": []} | {"borrower_name": "Morgan Harborview Machine Works LLC", "requested_amount": 480000, "risk | missing_info; review_flag; <root>: 'term_months' is a required property; <root>: 'missing_ |
| credit-012 | Applicant: Riley Cedar Falls Software Studio LLC | {"borrower_name": "Riley Cedar Falls Software Studio LLC", "requested_amount": 240000, "risks": ["LOW_DSCR"]} | {"borrower_name": "Riley Cedar Falls Software Studio LLC", "requested_amount": 240000, "ri | risks; review_flag; <root>: 'term_months' is a required property; <root>: 'missing_info' i |
| credit-013 | Applicant: Casey Pinecrest Machine Works LLC | {"borrower_name": "Casey Pinecrest Machine Works LLC", "requested_amount": 85000, "risks": ["LOW_DSCR"]} | {"borrower_name": "Casey Pinecrest Machine Works LLC", "requested_amount": 85000, "risks": | risks; review_flag; <root>: 'term_months' is a required property; <root>: 'missing_info' i |
| credit-014 | Applicant: Sage Lakeshore Landscaping LLC | {"borrower_name": "Sage Lakeshore Landscaping LLC", "requested_amount": 150000, "risks": []} | {"borrower_name": "Sage Lakeshore Landscaping LLC", "requested_amount": 150000, "risks": [ | risks; missing_info; review_flag; <root>: 'term_months' is a required property; <root>: 'm |
| credit-015 | Applicant: Harper Maplewood Machine Works LLC | {"borrower_name": "Harper Maplewood Machine Works LLC", "requested_amount": 85000, "risks": []} | {"borrower_name": "Harper Maplewood Machine Works LLC", "requested_amount": 85000, "risks" | risks; review_flag; <root>: 'term_months' is a required property; <root>: 'missing_info' i |
| credit-016 | Applicant: Avery Lakeshore Dental Group LLC | {"borrower_name": "Avery Lakeshore Dental Group LLC", "requested_amount": 750000, "risks": ["LOW_DSCR"]} | {"borrower_name": "Avery Lakeshore Dental Group LLC", "requested_amount": 750000, "risks": | review_flag; <root>: 'term_months' is a required property; <root>: 'missing_info' is a req |
| credit-017 | Applicant: Morgan Ridgefield Cold Storage LLC | {"borrower_name": "Morgan Ridgefield Cold Storage LLC", "requested_amount": 240000, "risks": []} | {"borrower_name": "Morgan Ridgefield Cold Storage LLC", "requested_amount": 240000, "risks | missing_info; review_flag; <root>: 'term_months' is a required property; <root>: 'missing_ |
| credit-018 | Applicant: Morgan Maplewood Dental Group LLC | {"borrower_name": "Morgan Maplewood Dental Group LLC", "requested_amount": 85000, "risks": []} | {"borrower_name": "Morgan Maplewood Dental Group LLC", "requested_amount": 85000, "risks": | risks; review_flag; <root>: 'term_months' is a required property; <root>: 'missing_info' i |
| credit-019 | Applicant: Casey Lakeshore Landscaping LLC | {"borrower_name": "Casey Lakeshore Landscaping LLC", "requested_amount": 150000, "risks": ["HIGH_LTV"]} | {"borrower_name": "Casey Lakeshore Landscaping LLC", "requested_amount": 150000, "risks":  | review_flag; <root>: 'term_months' is a required property; <root>: 'missing_info' is a req |
| credit-020 | Applicant: Quinn Harborview Software Studio LLC | {"borrower_name": "Quinn Harborview Software Studio LLC", "requested_amount": 750000, "risks": ["LOW_DSCR"]} | {"borrower_name": "Quinn Harborview Software Studio LLC", "requested_amount": 750000, "ris | missing_info; review_flag; <root>: 'term_months' is a required property; <root>: 'missing_ |
| credit-021 | Applicant: Emerson Cedar Falls Landscaping LLC | {"borrower_name": "Emerson Cedar Falls Landscaping LLC", "requested_amount": 1250000, "risks": []} | {"borrower_name": "Emerson Cedar Falls Landscaping LLC", "requested_amount": 1250000, "ris | risks; review_flag; <root>: 'term_months' is a required property; <root>: 'missing_info' i |
| credit-022 | Applicant: Rowan Pinecrest Landscaping LLC | {"borrower_name": "Rowan Pinecrest Landscaping LLC", "requested_amount": 240000, "risks": []} | {"borrower_name": "Rowan Pinecrest Landscaping LLC", "requested_amount": 240000, "risks":  | risks; review_flag; <root>: 'term_months' is a required property; <root>: 'missing_info' i |
| credit-023 | Applicant: Rowan Lakeshore Cold Storage LLC | {"borrower_name": "Rowan Lakeshore Cold Storage LLC", "requested_amount": 2000000, "risks": []} | {"borrower_name": "Rowan Lakeshore Cold Storage LLC", "requested_amount": 2000000, "risks" | risks; missing_info; review_flag; <root>: 'term_months' is a required property; <root>: 'm |
| credit-024 | Applicant: Casey Cedar Falls Dental Group LLC | {"borrower_name": "Casey Cedar Falls Dental Group LLC", "requested_amount": 480000, "risks": []} | {"borrower_name": "Casey Cedar Falls Dental Group LLC", "requested_amount": 480000, "risks | risks; review_flag; <root>: 'term_months' is a required property; <root>: 'missing_info' i |
| credit-025 | Applicant: Riley Harborview Bakery LLC | {"borrower_name": "Riley Harborview Bakery LLC", "requested_amount": 150000, "risks": ["HIGH_LTV"]} | {"borrower_name": "Riley Harborview Bakery LLC", "requested_amount": 150000, "risks": ["HI | risks; missing_info; review_flag; <root>: 'term_months' is a required property; <root>: 'm |
