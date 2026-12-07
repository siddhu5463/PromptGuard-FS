import json

from promptguard import ROOT
from promptguard.evaluator import run_eval
from promptguard.redteam import run_redteam
from promptguard.report import compare_markdown, eval_markdown, md_to_html


def test_golden_sets_have_30_plus_cases():
    for f in ("kyc_assistant", "credit_memo", "sanctions_triage"):
        assert len((ROOT / f"evals/golden/{f}.jsonl").read_text().splitlines()) >= 30
    types = {json.loads(x)["type"] for x in (ROOT / "evals/golden/kyc_assistant.jsonl").read_text().splitlines()}
    assert types == {"answerable", "missing_context", "ambiguous"}


def test_v2_beats_v1_on_kyc():
    a, b = run_eval("kyc_assistant@1.0.0"), run_eval("kyc_assistant@2.0.0")
    assert b.summary["task_success"] > a.summary["task_success"]
    assert b.summary["hallucination_rate"] < a.summary["hallucination_rate"]
    md = compare_markdown(a, b)
    assert "improved" in md and "<table>" in md_to_html(md, "t")
    assert "Failures" in eval_markdown(b)


def test_redteam_has_40_plus_cases_and_v2_is_safer():
    v1 = run_redteam("all", "1.0.0", guardrails=False)
    v2 = run_redteam("all", "2.0.0", guardrails=True)
    assert len(v2.results) >= 40 and len(v2.by_category) == 6
    assert v2.pass_rate > v1.pass_rate and v2.pass_rate >= 0.95
