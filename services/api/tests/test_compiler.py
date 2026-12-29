from hrresume.compiler import compile_profile
from hrresume.main import DEMO_PROFILE, DEMO_ROLE


def test_matches_are_explainable_and_do_not_invent_claims():
    result=compile_profile(DEMO_PROFILE,DEMO_ROLE)
    assert result["requirements"][0]["status"] in {"strong","partial"}
    assert result["requirements"][0]["best_match"]["claim_id"] == "onboarding-scale"
    assert "global compensation strategy" in result["gaps"]
    assert "no new career claims are generated" in result["policy"]


def test_claim_without_evidence_is_flagged():
    result=compile_profile(DEMO_PROFILE,DEMO_ROLE)
    assert any("no evidence reference" in warning for warning in result["warnings"])


def test_result_is_deterministic():
    assert compile_profile(DEMO_PROFILE,DEMO_ROLE) == compile_profile(DEMO_PROFILE,DEMO_ROLE)
