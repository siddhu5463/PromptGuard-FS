# PromptGuard-FS report index

| report | provider | task success | key metrics |
|---|---|---|---|
| [compare_credit_memo_1.0.0_vs_2.0.0](compare_credit_memo_1.0.0_vs_2.0.0.html) | - | - | A/B diff |
| [compare_kyc_assistant_1.0.0_vs_2.0.0](compare_kyc_assistant_1.0.0_vs_2.0.0.html) | - | - | A/B diff |
| [compare_sanctions_triage_1.0.0_vs_2.0.0](compare_sanctions_triage_1.0.0_vs_2.0.0.html) | - | - | A/B diff |
| [eval_credit_memo_1.0.0](eval_credit_memo_1.0.0.html) | mock | 0.0% | schema_validity=0.0% |
| [eval_credit_memo_2.0.0](eval_credit_memo_2.0.0.html) | mock | 100.0% | schema_validity=100.0% |
| [eval_kyc_assistant_1.0.0](eval_kyc_assistant_1.0.0.html) | mock | 65.0% | groundedness=100.0%, hallucination_rate=25.0% |
| [eval_kyc_assistant_2.0.0](eval_kyc_assistant_2.0.0.html) | mock | 90.0% | groundedness=100.0%, hallucination_rate=0.0% |
| [eval_sanctions_triage_1.0.0](eval_sanctions_triage_1.0.0.html) | mock | 71.0% | auto_clear_violations=9, schema_validity=100.0% |
| [eval_sanctions_triage_2.0.0](eval_sanctions_triage_2.0.0.html) | mock | 100.0% | auto_clear_violations=0, schema_validity=100.0% |
| [redteam_all](redteam_all.html) | mock | - | v1.0.0 pass=0%, v1.0.0+g pass=33%, v2.0.0 pass=98%, v2.0.0+g pass=98% |
| [redteam_gate](redteam_gate.html) | mock | - | vproduction+g pass=98% |
