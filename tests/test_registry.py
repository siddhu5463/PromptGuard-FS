import pytest

from promptguard.registry import Prompt, Registry


def test_registry_loads_two_versions_per_use_case():
    reg = Registry()
    for pid in ("kyc_assistant", "credit_memo", "sanctions_triage"):
        assert {"1.0.0", "2.0.0"} <= set(reg.prompts[pid])
        assert reg.get(f"{pid}@production").version == "2.0.0"
        assert reg.get(pid).version == "2.0.0"


def test_unknown_version_raises():
    with pytest.raises(KeyError):
        Registry().get("kyc_assistant@9.9.9")


def test_semver_enforced():
    base = Registry().get("kyc_assistant@2.0.0").model_dump()
    base["version"] = "v2"
    with pytest.raises(ValueError):
        Prompt(**base)


def test_render_messages_includes_few_shot():
    p = Registry().get("kyc_assistant@2.0.0")
    msgs = p.render_messages(context="[KYC-001:1] x", question="q?")
    assert msgs[0]["role"] == "system" and msgs[-1]["content"].endswith("QUESTION: q?\n")
    assert len(msgs) == 2 + 2 * len(p.few_shot)
