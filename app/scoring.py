DEFAULT_WEIGHTS = {"price": 0.6, "lead": 0.25, "reliability": 0.15}

def score_offers(rows: list[dict], weights: dict | None = None) -> list[dict]:
    """rows: total, lead_days, reliability. Score 0..1, больше — лучше."""
    w = {**DEFAULT_WEIGHTS, **(weights or {})}
    if not rows:
        return []
    min_total = min(r["total"] for r in rows)
    min_lead = min(r["lead_days"] for r in rows) or 1
    out = []
    for r in rows:
        price_norm = min_total / r["total"] if r["total"] else 1.0
        lead_norm = min_lead / r["lead_days"] if r["lead_days"] else 1.0
        score = w["price"] * price_norm + w["lead"] * lead_norm + w["reliability"] * r["reliability"]
        out.append({**r, "score": round(score, 4)})
    return out