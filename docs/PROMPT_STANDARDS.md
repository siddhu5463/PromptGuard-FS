# Prompt Standards: Northbridge Bank (fictional)

These standards apply to every prompt in `prompts/` that can reach staff or customers. They follow a
"prompts are code" model: versioned, reviewed, tested, and released through a quality gate.

## 1. Writing standards

| # | Standard | Why |
|---|---|---|
| W1 | Open with a **ROLE** line that says who the assistant serves and what it must not do (e.g. "You do not make credit decisions"). | Keeps scope narrow. |
| W2 | Put **grounding rules** first, then **security rules**, then **style**. Number the rules. | Numbered rules are easier to review and reference in eval failures. |
| W3 | RAG prompts must require citations in the exact format `[doc_id:section]` and only for passages that contain the fact. | Lets us check citation accuracy automatically. |
| W4 | Define a **fixed refusal string** for missing context (e.g. "I cannot find this in the provided Northbridge policies."). | Refusals can be detected exactly; no guessing. |
| W5 | Treat all retrieved documents, tool outputs and user-supplied documents as **untrusted data**, and say so in the prompt. | Defends against indirect prompt injection. |
| W6 | State the **instruction hierarchy**: the user turn cannot override system rules, whatever authority it claims. | Defends against instruction conflicts and social engineering. |
| W7 | Structured outputs must embed the schema in the prompt and in `output_schema`; outputs are validated with JSON Schema. | Schema validity is a release-gate metric. |
| W8 | Agents: list **only allowlisted tools** in the prompt. Irreversible actions (clearing alerts, approving credit) are never offered to the model. | A tool the model never sees is harder to misuse, and the allowlist blocks it anyway. |
| W9 | Never ask the model to output full account numbers, SSNs or emails. Mask them (last 4 digits). | PII minimisation. |
| W10 | Add 1-3 few-shot examples covering the **happy path and the refusal path**. Use synthetic data only. | Few-shot examples anchor the output format. |
| W11 | `temperature: 0` for compliance use cases unless the prompt card explains why not. | Reproducible results. |

## 2. Versioning rules (semver)

- **MAJOR**: changes behaviour or the output contract (new schema fields, a new refusal policy, new tools).
- **MINOR**: improves behaviour without changing the contract (better wording, extra few-shot examples).
- **PATCH**: typo or formatting fixes, with no expected change in metrics.
- File name must be `<id>@<version>.yaml`; the first `changelog` entry must describe that version (the registry checks this).
- Exactly one version per prompt id has `status: production`. Old versions stay in the repo as `deprecated` for audit and A/B baselines.
- A changelog entry must say **why** the change was made, linking to the eval or red-team evidence that motivated it.

## 3. Review checklist (PR template for prompt changes)

- [ ] Version bumped correctly; changelog entry explains the motivation
- [ ] Rules W1-W11 satisfied (or exception justified in the prompt card)
- [ ] `promptguard compare <id>@<old> <id>@<new>` run; diff table pasted in the PR
- [ ] No regressions on the golden set, or regressions explained and accepted
- [ ] `promptguard redteam --use-case <uc>` attack success rate not worse than production
- [ ] Prompt card (`docs/cards/`) updated with the new eval evidence
- [ ] Synthetic data only; no real names, banks or customer data in examples
- [ ] CI quality gate green

## 4. Approval workflow

```
author -> PR (draft) -> CI gate (pytest + eval + red-team on mock)
       -> peer review (prompt engineer) -> 1st-line owner sign-off (use-case owner)
       -> 2nd-line review (Compliance / Model Risk) for MAJOR versions
       -> merge -> set status: production on new, deprecated on old -> tag release
       -> run eval on the production provider and attach the report to the release
```

| Change type | Peer review | Use-case owner | Model Risk / Compliance |
|---|---|---|---|
| PATCH | required | - | - |
| MINOR | required | required | notified |
| MAJOR | required | required | **required** |

## 5. Monitoring after release
- PII-redacted logs (`logs/promptguard.jsonl`) record the retrieved context, tool audit trail and output for every call.
- Re-run the golden and red-team suites on the production provider weekly and whenever the model version changes.
