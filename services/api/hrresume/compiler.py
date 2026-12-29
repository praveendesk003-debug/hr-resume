import re
from .models import Profile, RoleBrief

ALIASES = {
    "hris": "human resources information system", "hr analytics": "people analytics",
    "employee onboarding": "onboarding", "people ops": "people operations",
    "talent acquisition": "recruiting", "employee relations": "employee relations",
}
STOP = {"the", "and", "for", "with", "from", "into", "using", "build", "manage", "lead", "strong", "ability", "experience", "knowledge", "of", "to", "a", "an"}


def terms(text: str) -> set[str]:
    value = text.lower()
    for source, target in ALIASES.items():
        value = value.replace(source, target)
    return {w for w in re.findall(r"[a-z0-9+#.]+", value) if len(w) > 1 and w not in STOP}


def compile_profile(profile: Profile, role: RoleBrief) -> dict:
    """Explainable requirement-to-achievement ranking; never generates claims."""
    rows = []
    for requirement in role.requirements:
        req_terms = terms(requirement.label + " " + " ".join(requirement.skills))
        req_skills = {s.strip().lower() for s in requirement.skills}
        ranked = []
        for claim in profile.achievements:
            claim_terms = terms(claim.text)
            claim_skills = {s.strip().lower() for s in claim.skills}
            matched_terms = sorted(req_terms & claim_terms)
            matched_skills = sorted(req_skills & claim_skills)
            lexical = len(matched_terms) / max(1, len(req_terms))
            skill = len(matched_skills) / max(1, len(req_skills)) if req_skills else lexical
            relevance = .55 * skill + .45 * lexical
            evidence_strength = min(1.0, len(claim.evidence) / 2)
            score = .78 * relevance + .22 * evidence_strength if relevance else 0.0
            if score > 0:
                ranked.append({"claim_id": claim.id, "claim": claim.text,
                    "score": round(score, 3), "matched_terms": matched_terms,
                    "matched_skills": matched_skills,
                    "evidence": [e.model_dump(mode="json") for e in claim.evidence],
                    "evidence_strength": round(evidence_strength, 2)})
        ranked.sort(key=lambda x: (-x["score"], x["claim_id"]))
        best = ranked[0] if ranked else None
        status = "strong" if best and best["score"] >= .65 else "partial" if best and best["score"] >= .3 else "gap"
        rows.append({"requirement": requirement.model_dump(), "status": status, "best_match": best,
                     "alternatives": ranked[1:3]})
    coverage = sum(1 for r in rows if r["status"] in ("strong", "partial")) / max(1, len(rows))
    warnings = []
    if "@" not in profile.email or "." not in profile.email.rsplit("@", 1)[-1]:
        warnings.append("Add a valid contact email before exporting.")
    if not profile.achievements:
        warnings.append("Add achievement bullets before tailoring this profile.")
    if any(len(a.text.split()) > 45 for a in profile.achievements):
        warnings.append("One or more achievement bullets exceed 45 words.")
    if any(not a.evidence for a in profile.achievements):
        warnings.append("Some achievement claims have no evidence reference; review them before sharing.")
    gaps = [r["requirement"]["label"] for r in rows if r["status"] == "gap"]
    return {"profile_id": profile.id, "role_title": role.title, "coverage": round(coverage, 3),
            "requirements": rows, "gaps": gaps, "warnings": warnings,
            "policy": "Suggestions rank user-authored claims only; no new career claims are generated."}
