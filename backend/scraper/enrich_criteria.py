"""Build data/scheme_criteria.json from each scheme's real myScheme page.

    python scraper/enrich_criteria.py      # needs GROQ_API_KEY and Chrome

Resumable: schemes already in the file are skipped. The output is committed, so
deploys need neither Chrome scraping nor an LLM to match accurately.
"""

import json
import os
import re
import sys
import time

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.config import settings  # noqa: E402
from services import scheme_verify_service as verify  # noqa: E402
from services.criteria import CRITERIA_PATH, GROUPS, clean_criteria  # noqa: E402
from services.scheme_cache import _load_from_file  # noqa: E402

PROMPT = f"""Extract who may apply for an Indian welfare scheme. Reply with one JSON object:
{{"gender": "female"|"male"|"transgender"|null,
 "age_min": int|null, "age_max": int|null,
 "income_max": annual family income ceiling in rupees as int|null,
 "occupations": list from ["student","farmer","govt","other"] or null if anyone,
 "groups": list from {json.dumps(GROUPS)}; the applicant MUST belong to at least one; [] if open to all,
 "conditions": up to 3 short plain-English sentences for MUST-HAVE requirements not captured above
   (course, year of study, marks, land owned, marital status, institution, prior registration),
 "documents": up to 8 short names of documents the applicant must submit; no instructions or notes}}
Use only what the text states. Use null or [] when unsure. A preference or priority is not a requirement."""

MODELS = [settings.groq_model, *settings.groq_fallback_models]


def ask(text: str) -> dict:
    """Rotate models on rate limits; each has its own quota."""
    waits = []
    for attempt in range(40):
        model = MODELS[attempt % len(MODELS)]
        body = {"model": model, "temperature": 0, "max_tokens": 1500,
                "response_format": {"type": "json_object"},
                "messages": [{"role": "system", "content": PROMPT}, {"role": "user", "content": text}]}
        if "gpt-oss" in model:
            body["reasoning_effort"] = "low"
        r = requests.post(f"{settings.groq_base_url}/chat/completions", json=body, timeout=90,
                          headers={"Authorization": f"Bearer {settings.groq_api_key}"})
        if r.status_code == 200:
            try:
                return json.loads(r.json()["choices"][0]["message"]["content"])
            except ValueError:
                continue
        if r.status_code == 429:
            m = re.search(r"try again in (?:(\d+)h)?(?:(\d+)m)?([\d.]+)s", r.text)
            waits.append(int(m[1] or 0) * 3600 + int(m[2] or 0) * 60 + float(m[3]) if m else 20)
            if len(waits) >= len(MODELS):
                if min(waits) > 600:
                    raise SystemExit("Groq daily quota used up; run again later to resume.")
                time.sleep(min(waits) + 1)
                waits = []
        else:
            print("  Groq", model, r.status_code, r.text[:160], flush=True)
    raise SystemExit("Groq kept failing; run again later to resume.")


def main() -> None:
    done = {}
    if os.path.exists(CRITERIA_PATH):
        with open(CRITERIA_PATH, encoding="utf-8") as f:
            done = json.load(f)
    schemes = _load_from_file()
    for i, s in enumerate(schemes, 1):
        sid = s.get("scheme_id")
        if sid in done:
            continue
        sections = verify._fetch_sections(s.get("official_portal_url", ""))
        if not sections or not sections["eligibility"]:
            print(i, sid, "no page", flush=True)
            continue
        text = (f"Scheme: {s.get('name')}\nELIGIBILITY:\n" + "\n".join(sections["eligibility"])[:2500]
                + "\nDOCUMENTS:\n" + "\n".join(sections["documents"])[:900])
        done[sid] = clean_criteria(ask(text))
        with open(CRITERIA_PATH, "w", encoding="utf-8") as f:
            json.dump(done, f, indent=1, ensure_ascii=False)
        print(i, "of", len(schemes), sid, "ok", flush=True)
    verify._kill_driver()
    print("finished:", len(done), "of", len(schemes))


if __name__ == "__main__":
    main()
