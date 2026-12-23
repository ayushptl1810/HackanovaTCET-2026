"""Eligibility criteria read from each scheme's official page.

data/scheme_criteria.json (built by scraper/enrich_criteria.py) replaces the
rules guessed from names and tags, for every scheme it covers.
"""

import json
import os
from typing import Any, Dict, List

CRITERIA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "scheme_criteria.json")

# Things a citizen can belong to. The web questionnaire offers the same list.
GROUPS = [
    "people with disabilities", "ex-servicemen families", "safai karamcharis",
    "scheduled castes", "scheduled tribes", "backward classes", "minority communities",
    "below poverty line households", "registered workers", "fishermen",
    "weavers and artisans", "faculty members and institutions",
]
_OCCUPATIONS = ["student", "farmer", "govt", "other"]
UNCONFIRMED = "Eligibility could not be confirmed from an official listing"
UNREAD_LIMITS = "Check who can apply on the official page"


def _int(value: Any, low: int, high: int):
    ok = isinstance(value, (int, float)) and not isinstance(value, bool) and low <= value <= high
    return int(value) if ok else None


def _strings(value: Any, limit: int) -> List[str]:
    items = value if isinstance(value, list) else []
    return [str(v).strip()[:160] for v in items if str(v).strip()][:limit]


def clean_criteria(raw: Dict[str, Any]) -> Dict[str, Any]:
    """Keep only values the matcher understands (the source is an LLM)."""
    gender = str(raw.get("gender") or "").lower()
    occupations = [o for o in _strings(raw.get("occupations"), 4) if o in _OCCUPATIONS]
    return {
        "gender": gender if gender in ("female", "male", "transgender") else None,
        "age_min": _int(raw.get("age_min"), 1, 100),
        "age_max": _int(raw.get("age_max"), 1, 110),
        "income_max": _int(raw.get("income_max"), 10_000, 10_000_000),
        "occupations": occupations if 0 < len(occupations) < len(_OCCUPATIONS) else None,
        "groups": [g for g in _strings(raw.get("groups"), 12) if g in GROUPS],
        "conditions": _strings(raw.get("conditions"), 3),
        "documents": _strings(raw.get("documents"), 8),
    }


def to_rules(c: Dict[str, Any]) -> List[Dict[str, Any]]:
    pairs = [
        ("gender", "equals", c.get("gender")),
        ("age", "greater_than_or_equal", c.get("age_min")),
        ("age", "less_than_or_equal", c.get("age_max")),
        ("income", "less_than_or_equal", c.get("income_max")),
        ("occupation", "in", c.get("occupations")),
        ("group", "in", c.get("groups")),
    ]
    return [{"profile_field": f, "operator": op, "value": v, "is_mandatory": True}
            for f, op, v in pairs if v]


def apply_criteria(schemes: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    if not os.path.exists(CRITERIA_PATH):
        return schemes
    with open(CRITERIA_PATH, encoding="utf-8") as f:
        criteria = json.load(f)
    out = []
    for s in schemes:
        c = criteria.get(s.get("scheme_id"))
        if c:
            rules = to_rules(c)
            # Nothing extracted is more likely a missed restriction than a scheme for everyone.
            s = {**s, "eligibility_rules": rules,
                 "conditions": c.get("conditions") or ([] if rules else [UNREAD_LIMITS]),
                 "documents_required": c.get("documents") or s.get("documents_required", [])}
        else:
            # No readable official page: guessed rules may rule out, never confirm.
            s = {**s, "conditions": [UNCONFIRMED]}
        out.append(s)
    return out
