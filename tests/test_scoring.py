from app.scoring import score_offers

ROWS = [
    {"supplier": "A", "total": 100.0, "lead_days": 40, "reliability": 0.8},
    {"supplier": "B", "total": 110.0, "lead_days": 5, "reliability": 0.95},
]

def test_weights_shift_best():
    scored = score_offers(ROWS, {"price": 0.6, "lead": 0.25, "reliability": 0.15})
    assert max(scored, key=lambda r: r["score"])["supplier"] == "B"

def test_price_only():
    scored = score_offers(ROWS, {"price": 1.0, "lead": 0.0, "reliability": 0.0})
    assert max(scored, key=lambda r: r["score"])["supplier"] == "A"

def test_single_offer():
    rows = [{"supplier": "A", "total": 50.0, "lead_days": 3, "reliability": 0.9}]
    assert score_offers(rows)[0]["score"] == round(0.6 + 0.25 + 0.15 * 0.9, 4)

def test_empty():
    assert score_offers([]) == []