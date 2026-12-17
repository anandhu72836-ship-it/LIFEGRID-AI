"""Transparent rule-based demo triage. Not a medical diagnosis or validated clinical AI."""

def analyze_emergency(kind, description):
    text = (kind + " " + description).lower()
    high_terms = ["unconscious", "not breathing", "severe bleeding", "chest pain",
                  "stroke", "seizure", "fire", "major accident", "severe burn"]
    medium_terms = ["fracture", "fever", "injury", "fall", "pain", "vomiting",
                    "breathing difficulty", "allergic"]
    if any(term in text for term in high_terms):
        return {
            "priority": "HIGH", "risk_score": 90,
            "warning": "High-priority keywords detected in the report.",
            "recommendation": "Demo guidance: seek immediate help from local emergency services. Do not rely on this prototype for triage."
        }
    if any(term in text for term in medium_terms):
        return {
            "priority": "MEDIUM", "risk_score": 55,
            "warning": "Potentially urgent keywords detected in the report.",
            "recommendation": "Demo guidance: arrange prompt assessment by a qualified professional."
        }
    return {
        "priority": "LOW", "risk_score": 25,
        "warning": "No configured high-priority keywords detected. This does not mean the situation is safe.",
        "recommendation": "Demo guidance: have the situation assessed by an appropriate professional if concerned."
    }
