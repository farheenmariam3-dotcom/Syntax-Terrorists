"""
risk_engine.py - Team Syntax Terrorists (owner: Ritika)
The "AI element": an intelligent, explainable supplier risk-scoring engine.

assess_risk(supplier) -> {"score": int (0-100), "level": "Low"|"Medium"|"High", "reasons": [str, ...]}

How it works
------------
Every supplier starts at 0 points. Each risk signal adds points, and every
time points are added we record a plain-English reason, so the manager can
see exactly WHY a supplier got its rating.

  Missing GST / licence / certifications  -> +40 and ALWAYS High risk (hard flag)
  Quality complaints                      -> +10 each (max +30)
  On-time delivery  < 80%                 -> +20   (80-89%: +10)
  Quality rating    < 3                   -> +20   (3 to 3.9: +10)
  Financial stability Poor                -> +20   (Average: +10)
  Compliance Non-compliant                -> +25   (Partial: +10)
  Excellent record (all docs, >=95% on time,
  rating >=4.5, no complaints)            -> -10   (rewards good suppliers)

  Final score is kept between 0 and 100.
  0-30 = Low, 31-60 = Medium, 61+ = High.
"""

MANDATORY_DOCS = [
    ("gst_submitted", "GST registration"),
    ("license_submitted", "Business licence"),
    ("certifications_submitted", "Required certifications"),
]


def _num(value, default):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def assess_risk(supplier):
    s = supplier or {}
    score = 0
    reasons = []

    # 1. Mandatory documents (hard flag)
    missing = [label for field, label in MANDATORY_DOCS if not s.get(field)]
    if missing:
        score += 40
        reasons.append(f"Mandatory document missing: {', '.join(missing)} (+40, automatic High risk)")

    # 2. Quality complaints
    complaints = int(_num(s.get("quality_complaints"), 0))
    if complaints > 0:
        pts = min(30, complaints * 10)
        score += pts
        word = "complaint" if complaints == 1 else "complaints"
        reasons.append(f"{complaints} quality {word} on record (+{pts})")

    # 3. Delivery performance
    delivery = _num(s.get("on_time_delivery_pct"), 100)
    if delivery < 80:
        score += 20
        reasons.append(f"Poor delivery: only {delivery:.0f}% of orders on time, below 80% (+20)")
    elif delivery < 90:
        score += 10
        reasons.append(f"Delivery could improve: {delivery:.0f}% of orders on time (+10)")

    # 4. Quality rating
    rating = _num(s.get("quality_rating"), 5)
    if rating < 3:
        score += 20
        reasons.append(f"Low quality rating: {rating:.1f} out of 5 (+20)")
    elif rating < 4:
        score += 10
        reasons.append(f"Average quality rating: {rating:.1f} out of 5 (+10)")

    # 5. Financial stability
    financial = s.get("financial_stability") or "Average"
    if financial == "Poor":
        score += 20
        reasons.append("Financial stability is Poor - risk of supply disruption (+20)")
    elif financial == "Average":
        score += 10
        reasons.append("Financial stability is Average (+10)")

    # 6. Compliance
    compliance = s.get("compliance_status") or "Partial"
    if compliance == "Non-compliant":
        score += 25
        reasons.append("Does not meet minimum compliance standards (+25)")
    elif compliance == "Partial":
        score += 10
        reasons.append("Only partially meets compliance standards (+10)")

    # 7. Reward an excellent track record
    excellent = (not missing and complaints == 0 and delivery >= 95 and rating >= 4.5
                 and financial == "Good" and compliance == "Compliant")
    if excellent:
        score -= 10
        reasons.append("Excellent track record: complete documents and top performance (-10)")

    score = max(0, min(100, score))

    if missing or score > 60:
        level = "High"
    elif score > 30:
        level = "Medium"
    else:
        level = "Low"

    if not reasons:
        reasons.append("All documents submitted and performance is good")

    return {"score": int(score), "level": level, "reasons": reasons}


if __name__ == "__main__":
    tests = {
        "GOOD supplier": dict(gst_submitted=True, license_submitted=True, certifications_submitted=True,
                              on_time_delivery_pct=97, quality_rating=4.8, quality_complaints=0,
                              financial_stability="Good", compliance_status="Compliant"),
        "AVERAGE supplier": dict(gst_submitted=True, license_submitted=True, certifications_submitted=True,
                                 on_time_delivery_pct=84, quality_rating=3.5, quality_complaints=1,
                                 financial_stability="Average", compliance_status="Compliant"),
        "BAD supplier": dict(gst_submitted=False, license_submitted=True, certifications_submitted=True,
                             on_time_delivery_pct=70, quality_rating=2.5, quality_complaints=3,
                             financial_stability="Poor", compliance_status="Partial"),
    }
    for name, supplier in tests.items():
        result = assess_risk(supplier)
        print(f"\n{name}: {result['level']} risk, score {result['score']}")
        for r in result["reasons"]:
            print("   -", r)


# =====================================================================
#  AI ADVICE: recommended decision + how to lower the risk
# =====================================================================

def recommend_action(supplier, result=None):
    """Suggest a decision. The manager still makes the final call."""
    result = result or assess_risk(supplier)
    s = supplier or {}
    missing = [label for field, label in MANDATORY_DOCS if not s.get(field)]
    if missing:
        return {"action": "Request Documents",
                "why": f"Ask the supplier to submit: {', '.join(missing)}. Re-assess once received."}
    if result["level"] == "Low":
        return {"action": "Approve", "why": "Documents are complete and performance meets our standards."}
    if result["level"] == "Medium":
        return {"action": "Request Documents",
                "why": "Approve only after an improvement plan or latest audit report is received."}
    return {"action": "Reject",
            "why": "Too many risk signals. Reject now, or review again after major improvements."}


def improvement_tips(supplier):
    """Concrete steps that would lower this supplier's risk score, with points saved."""
    s = supplier or {}
    tips = []
    for field, label in MANDATORY_DOCS:
        if not s.get(field):
            tips.append(f"Submit {label} - removes the automatic High-risk flag")
    complaints = int(_num(s.get("quality_complaints"), 0))
    if complaints:
        tips.append(f"Resolve quality complaints - each one closed saves 10 points (up to {min(30, complaints * 10)})")
    delivery = _num(s.get("on_time_delivery_pct"), 100)
    if delivery < 80:
        tips.append(f"Raise on-time delivery from {delivery:.0f}% to 90%+ - saves 20 points")
    elif delivery < 90:
        tips.append(f"Raise on-time delivery from {delivery:.0f}% to 90%+ - saves 10 points")
    rating = _num(s.get("quality_rating"), 5)
    if rating < 3:
        tips.append(f"Improve quality rating from {rating:.1f} to 4+ - saves 20 points")
    elif rating < 4:
        tips.append(f"Improve quality rating from {rating:.1f} to 4+ - saves 10 points")
    financial = s.get("financial_stability") or "Average"
    if financial != "Good":
        tips.append(f"Strengthen finances from {financial} to Good - saves {20 if financial == 'Poor' else 10} points")
    compliance = s.get("compliance_status") or "Partial"
    if compliance != "Compliant":
        tips.append(f"Become fully compliant - saves {25 if compliance == 'Non-compliant' else 10} points")
    if not tips:
        tips.append("No changes needed - this supplier already meets every standard")
    return tips
