import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.main import app
from app import models

engine = create_engine("sqlite:///./test.db", connect_args={"check_same_thread": False})
TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)

@pytest.fixture()
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()
    app.dependency_overrides[get_db] = override_get_db
    db = TestingSession()
    s1 = models.Supplier(name="ДешёвыйНоДолгий", reliability=0.85)
    s2 = models.Supplier(name="БыстрыйНадёжный", reliability=0.95)
    item = models.Item(sku="TEST-1", name="Тестовая позиция")
    db.add_all([s1, s2, item])
    db.commit()
    db.add(models.Offer(supplier_id=s1.id, item_id=item.id, price=100.0, lead_days=45, min_qty=10))
    db.add(models.Offer(supplier_id=s2.id, item_id=item.id, price=110.0, lead_days=5, min_qty=10))
    db.commit()
    db.close()
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()