"""Run from backend/:  pip install httpx && python tests/test_api.py   (no API keys, no network)."""

import os
import sys
import tempfile

os.environ.update(SEMANTIC_EMBEDDER="tfidf", ENVIRONMENT="development", ADMIN_TOKEN="t",
                  HAQSE_DB_PATH=os.path.join(tempfile.mkdtemp(), "test.db"))
for key in ("SARVAM_API_KEY", "GROQ_API_KEY"):
    os.environ[key] = ""
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient

import main
from services.eligibility import evaluate_scheme
from services.rule_extractor import derive_rules

SIM = {"x-simulator": "1"}
NEW = "+910000012345"


def press(c, path, digits="", phone=NEW, sid="sim-1", **extra):
    r = c.post("/api/voice" + path, headers=SIM,
               data={"CallSid": sid, "From": phone, "Digits": digits, **extra})
    assert r.status_code == 200, (path, r.status_code, r.text)
    return r.text


def run():
    with TestClient(main.app) as c:
        for path in ("/api/scraper/run", "/api/schemes/ingest", "/api/schemes/enrich",
                     "/api/schemes/cache/refresh", "/api/kyc/pan/verify"):
            assert c.post(path, json={}).status_code == 403, path
        assert c.post("/api/login/csc", json={}).status_code in (404, 405)
        # DigiLocker token is taken from a header only, never the URL.
        assert c.get("/api/digilocker/documents?access_token=x").status_code == 422

        # Simulator cannot act as a real person's number.
        r = c.post("/api/voice/schemes/check", headers=SIM,
                   data={"CallSid": "sim-x", "From": "+919812345678"})
        assert r.status_code == 403

        # A web account is recognised when Twilio reports it with +91.
        assert c.post("/api/auth/register",
                      json={"mobile_number": "0000055555", "pin": "4321"}).status_code == 200
        assert "PIN" in press(c, "/schemes/check", phone="+910000055555", sid="sim-2")
        assert "Incorrect" in press(c, "/schemes/pin-verify", "0000", sid="sim-2")
        assert "<Hangup" in press(c, "/schemes/pin-verify", "4321", sid="sim-2")

        # New caller: keypad answers, results, then save a PIN.
        press(c, "/incoming")
        press(c, "/language-selected", "1")
        assert "age" in press(c, "/schemes/check").lower()
        press(c, "/schemes/gender", "2")
        press(c, "/schemes/income", "2")
        press(c, "/schemes/occupation", "1")
        assert "register/pin" in press(c, "/schemes/results", "1")
        assert "saved" in press(c, "/register/pin", "2468")
        assert "PIN" in press(c, "/schemes/check")

        assert "We found" in press(c, "/search/results", SpeechResult="money for education")

    # Group-restricted and school-only schemes are never confirmed for an adult.
    scheme = {"eligibility_rules": derive_rules(["Scholarship"], "", "Scholarship For Disabled Child")}
    adult = {"age_slab": "18-35", "occupation": "student"}
    assert evaluate_scheme(adult, scheme).verdict == "needs_info"
    school = {"eligibility_rules": derive_rules([], "", "Pre Matric Scholarship")}
    assert evaluate_scheme(adult, school).verdict == "not_eligible"

    # State limits, groups and requirements the profile cannot answer.
    from services.criteria import clean_criteria, to_rules
    found = clean_criteria({"age_min": 18, "groups": ["scheduled castes", "made up"],
                            "conditions": ["3rd-year B.Tech student"], "income_max": "lots"})
    assert found["groups"] == ["scheduled castes"] and found["income_max"] is None
    s = {"eligibility_rules": to_rules(found), "conditions": found["conditions"]}
    me = {"age": 20, "groups": ["scheduled castes"]}
    assert evaluate_scheme(me, s).verdict == "needs_info"
    assert evaluate_scheme({**me, "groups": []}, s).verdict == "not_eligible"
    assert evaluate_scheme(me, {**s, "conditions": []}).verdict == "eligible"
    tripura = {"eligibility_rules": [], "conditions": [], "state_applicable": ["Tripura"]}
    assert evaluate_scheme({"state": "Delhi"}, tripura).verdict == "not_eligible"
    assert evaluate_scheme({"state": "Tripura"}, tripura).verdict == "eligible"
    from services.criteria import apply_criteria
    unread = apply_criteria([{"scheme_id": "no-such-page", "eligibility_rules": []}])[0]
    assert evaluate_scheme(me, unread).verdict == "needs_info"

    from services.scheme_verify_service import _documents_only
    assert _documents_only(["Candidates must provide the following:", "Aadhaar Card",
                            "Candidate must submit the feedback form."]) == ["Aadhaar Card"]

    # Live-verify page lines: blanks, tab labels and duplicates are dropped.
    from services.scheme_verify_service import _clean_lines
    assert _clean_lines(["Online", " Aadhaar Card\ufeff", "", "Aadhaar Card", "Apply Now"]) == ["Aadhaar Card"]
    print("all checks passed")


if __name__ == "__main__":
    run()
