from datetime import datetime
from sqlalchemy import String, Float, Integer, ForeignKey, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .database import Base

class Supplier(Base):
    __tablename__ = "suppliers"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200), unique=True)
    reliability: Mapped[float] = mapped_column(Float, default=1.0)  # доля поставок в срок — для скоринга, вечер 3
    payment_terms: Mapped[str] = mapped_column(String(100), default="предоплата 100%")

class Item(Base):
    __tablename__ = "items"
    id: Mapped[int] = mapped_column(primary_key=True)
    sku: Mapped[str] = mapped_column(String(100), unique=True)  # артикул
    name: Mapped[str] = mapped_column(String(300))
    unit: Mapped[str] = mapped_column(String(20), default="шт")

class Offer(Base):
    __tablename__ = "offers"
    id: Mapped[int] = mapped_column(primary_key=True)
    supplier_id: Mapped[int] = mapped_column(ForeignKey("suppliers.id"))
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"))
    price: Mapped[float] = mapped_column(Float)  # за единицу без НДС
    lead_days: Mapped[int] = mapped_column(Integer, default=7)
    min_qty: Mapped[int] = mapped_column(Integer, default=1)
    vat_rate: Mapped[float] = mapped_column(Float, default=0.2)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    supplier: Mapped[Supplier] = relationship()
    item: Mapped[Item] = relationship()