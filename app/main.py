import csv
import io
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from pydantic import BaseModel
from sqlalchemy.orm import Session
from .database import Base, engine, get_db
from . import models
from .scoring import score_offers
from fastapi.responses import RedirectResponse

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Procurement Helper",
    description="Подбор предложений поставщиков: скоринг цена/срок/надёжность, загрузка прайсов, экономия.",
    version="0.2.0",
)

class Weights(BaseModel):
    price: float = 0.6
    lead: float = 0.25
    reliability: float = 0.15

class NeedLine(BaseModel):
    sku: str
    qty: int

class CompareRequest(BaseModel):
    lines: list[NeedLine]
    weights: Weights = Weights()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/items")
def list_items(db: Session = Depends(get_db)):
    return [{"sku": i.sku, "name": i.name} for i in db.query(models.Item).all()]

@app.post("/compare")
def compare(req: CompareRequest, db: Session = Depends(get_db)):
    result = []
    for line in req.lines:
        item = db.query(models.Item).filter(models.Item.sku == line.sku).first()
        if not item:
            raise HTTPException(404, f"Артикул {line.sku} не найден")
        offers = (
            db.query(models.Offer)
            .filter(models.Offer.item_id == item.id, models.Offer.min_qty <= line.qty)
            .all()
        )
        if not offers:
            result.append({"sku": line.sku, "qty": line.qty, "offers": [], "best": None,
                           "comment": "нет предложений под такой объём"})
            continue
        rows = []
        for o in offers:
            rows.append({
                "supplier": o.supplier.name,
                "price": o.price,
                "lead_days": o.lead_days,
                "min_qty": o.min_qty,
                "reliability": o.supplier.reliability,
                "payment_terms": o.supplier.payment_terms,
                "total": round(o.price * line.qty, 2),
                "date": o.created_at.date().isoformat(),
            })
        scored = sorted(score_offers(rows, req.weights.model_dump()),
                        key=lambda r: r["score"], reverse=True)
        best = scored[0]
        cheapest = min(scored, key=lambda r: r["total"])
        avg_total = round(sum(r["total"] for r in scored) / len(scored), 2)
        result.append({
            "sku": line.sku,
            "qty": line.qty,
            "offers": scored,
            "best": best,
            "cheapest": cheapest,
            "savings_vs_avg": round(avg_total - cheapest["total"], 2),
            "savings_vs_max": round(max(r["total"] for r in scored) - cheapest["total"], 2),
        })
    return {
        "lines": result,
        "weights_used": req.weights.model_dump(),
        "total_best": round(sum(l["best"]["total"] for l in result if l["best"]), 2),
        "total_cheapest": round(sum(l["cheapest"]["total"] for l in result if l.get("cheapest")), 2),
    }

@app.post("/offers/upload")
def upload_offers(file: UploadFile = File(...), db: Session = Depends(get_db)):
    raw = file.file.read()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("cp1251", errors="replace")
    if not text.strip():
        raise HTTPException(400, "Пустой файл")
    header = text.splitlines()[0]
    delim = ";" if header.count(";") >= header.count(",") else ","
    reader = csv.DictReader(io.StringIO(text), delimiter=delim)
    required = {"sku", "supplier", "price", "lead_days", "min_qty"}
    if not reader.fieldnames or not required.issubset({h.strip() for h in reader.fieldnames}):
        raise HTTPException(400, f"Нужны колонки: {', '.join(sorted(required))}")
    created, new_suppliers, new_items, errors = 0, 0, 0, []
    for n, row in enumerate(reader, start=2):
        try:
            sku = row["sku"].strip()
            name = row["supplier"].strip()
            price = float(row["price"].replace(",", "."))
            lead = int(row["lead_days"])
            mq = int(row["min_qty"])
            if price <= 0 or lead < 0 or mq < 1:
                raise ValueError("некорректные числа")
            supplier = db.query(models.Supplier).filter_by(name=name).first()
            if not supplier:
                supplier = models.Supplier(name=name)
                db.add(supplier)
                db.flush()
                new_suppliers += 1
            item = db.query(models.Item).filter_by(sku=sku).first()
            if not item:
                item = models.Item(sku=sku, name=row.get("item_name") or sku)
                db.add(item)
                db.flush()
                new_items += 1
            db.add(models.Offer(supplier_id=supplier.id, item_id=item.id,
                                price=price, lead_days=lead, min_qty=mq))
            created += 1
        except Exception as e:
            errors.append({"row": n, "error": str(e)})
    db.commit()
    return {"offers_created": created, "new_suppliers": new_suppliers,
            "new_items": new_items, "errors": errors}

@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse("/docs")

@app.get("/report/savings")
def savings_report(db: Session = Depends(get_db)):
    out = []
    for item in db.query(models.Item).all():
        offers = db.query(models.Offer).filter_by(item_id=item.id).all()
        if not offers:
            continue
        prices = [o.price for o in offers]
        min_p, avg_p = min(prices), sum(prices) / len(prices)
        best = min(offers, key=lambda o: o.price)
        out.append({
            "sku": item.sku, "name": item.name, "offers_count": len(offers),
            "min_price": round(min_p, 4), "avg_price": round(avg_p, 4),
            "max_price": round(max(prices), 4), "best_supplier": best.supplier.name,
            "savings_pct_vs_avg": round((avg_p - min_p) / avg_p * 100, 2),
        })
    return {"items": out}