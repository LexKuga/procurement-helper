from .database import Base, engine, SessionLocal
from . import models

def run():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    if db.query(models.Supplier).count():
        print("Данные уже есть — пропускаю")
        db.close()
        return
    suppliers = [
        models.Supplier(name="ООО ЧипТрейд", reliability=0.95, payment_terms="отсрочка 14 дней"),
        models.Supplier(name="ООО ЭлектроКомплект", reliability=0.85, payment_terms="предоплата 100%"),
        models.Supplier(name="ООО ПассивОпт", reliability=0.92, payment_terms="отсрочка 7 дней"),
    ]
    items = [
        models.Item(sku="RC0805FR-0710KL", name="Резистор 10 кОм 1% 0805"),
        models.Item(sku="GRM21BR71H104KA01L", name="Конденсатор 100 нФ 50 В X7R 0805"),
        models.Item(sku="STM32F103C8T6", name="Микросхема STM32F103C8T6 LQFP-48"),
        models.Item(sku="LM1117MPX-3.3", name="Стабилизатор 3.3 В SOT-223"),
    ]
    db.add_all(suppliers + items)
    db.commit()
    # (поставщик, позиция, цена без НДС, срок дней, мин. партия)
    offers = [
        (0, 0, 0.90, 10, 1000), (1, 0, 0.75, 21, 5000), (2, 0, 0.85, 7, 1000),
        (0, 1, 2.10, 10, 500),  (1, 1, 1.80, 28, 4000), (2, 1, 2.00, 5, 1000),
        (0, 2, 152.0, 14, 10),  (1, 2, 139.0, 45, 100), (2, 2, 149.0, 10, 50),
        (0, 3, 18.5, 7, 100),   (1, 3, 16.9, 30, 1000), (2, 3, 17.8, 7, 250),
    ]
    for s, i, p, lead, mq in offers:
        db.add(models.Offer(supplier_id=suppliers[s].id, item_id=items[i].id,
                            price=p, lead_days=lead, min_qty=mq))
    db.commit()
    db.close()
    print("Готово: 3 поставщика, 4 позиции, 12 предложений")

if __name__ == "__main__":
    run()