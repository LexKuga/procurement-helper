def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}

def test_best_by_score_not_cheapest(client):
    r = client.post("/compare", json={"lines": [{"sku": "TEST-1", "qty": 100}]})
    assert r.status_code == 200
    line = r.json()["lines"][0]
    assert line["best"]["supplier"] == "БыстрыйНадёжный"
    assert line["cheapest"]["supplier"] == "ДешёвыйНоДолгий"

def test_price_only_weights(client):
    r = client.post("/compare", json={
        "lines": [{"sku": "TEST-1", "qty": 100}],
        "weights": {"price": 1, "lead": 0, "reliability": 0}})
    assert r.json()["lines"][0]["best"]["supplier"] == "ДешёвыйНоДолгий"

def test_min_qty_filter(client):
    r = client.post("/compare", json={"lines": [{"sku": "TEST-1", "qty": 5}]})
    assert r.json()["lines"][0]["best"] is None

def test_unknown_sku_404(client):
    r = client.post("/compare", json={"lines": [{"sku": "NOPE", "qty": 1}]})
    assert r.status_code == 404

def test_upload_csv(client):
    content = "sku;supplier;price;lead_days;min_qty\nNEW-1;НовыйПоставщик;5.5;7;100\n"
    r = client.post("/offers/upload",
                    files={"file": ("price.csv", content.encode("utf-8"), "text/csv")})
    assert r.status_code == 200
    assert r.json()["offers_created"] == 1
    assert any(i["sku"] == "NEW-1" for i in client.get("/items").json())

def test_savings_report(client):
    r = client.get("/report/savings")
    assert r.status_code == 200
    row = next(x for x in r.json()["items"] if x["sku"] == "TEST-1")
    assert row["min_price"] == 100.0