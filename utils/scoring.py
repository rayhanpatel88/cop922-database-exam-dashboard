def calculate_score(ticked: list[bool]) -> float:
    """Return percentage score from a list of boolean checklist responses."""
    if not ticked:
        return 0.0
    return round(100 * sum(ticked) / len(ticked), 1)


def interpret_score(score: float) -> dict:
    """Return grade band, label, and feedback for a given percentage score."""
    if score >= 90:
        return {
            "band": "90+",
            "label": "Distinction — Near-Flawless",
            "colour": "success",
            "feedback": "Your answer is complete, precise, and examiner-friendly. You have applied the concept correctly to the scenario, used technical terminology accurately, and included the level of mechanistic detail that earns distinction marks.",
        }
    elif score >= 80:
        return {
            "band": "80-89",
            "label": "Strong — Examiner-Friendly",
            "colour": "success",
            "feedback": "Strong answer. To reach 90+: add mechanistic detail (e.g., WAL for Atomicity, lossless join for BCNF), explicitly justify every design choice, and state all assumptions.",
        }
    elif score >= 70:
        return {
            "band": "70-79",
            "label": "Good — Solid Foundation",
            "colour": "info",
            "feedback": "Good answer with correct core content. To reach 80+: apply every point to the specific scenario, add evaluation of trade-offs, and justify your design choices rather than just stating them.",
        }
    elif score >= 60:
        return {
            "band": "60-69",
            "label": "Pass — Basic Level",
            "colour": "warning",
            "feedback": "Basic pass. You have the core concept but the answer is too general. Add concrete scenario examples, technical terminology, and evaluate limitations or trade-offs.",
        }
    else:
        return {
            "band": "<60",
            "label": "Weak — Insufficient",
            "colour": "error",
            "feedback": "Insufficient. Key elements are missing or incorrect. Review the model answer, identify which checklist items you missed, and rewrite from scratch using the correct structure.",
        }


def checklist_summary(items: list[str], ticked: list[bool]) -> list[dict]:
    """Pair checklist items with their tick status."""
    return [
        {"item": item, "ticked": tick}
        for item, tick in zip(items, ticked)
    ]
