from sqlalchemy import BigInteger, Boolean, Column, ForeignKey, String, Text
from sqlalchemy.orm import relationship

from .base import BaseModel


class Product(BaseModel):
    """A product that belongs to a category."""

    __tablename__ = "products"

    category_id = Column(
        ForeignKey("categories.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    name = Column(String(100), nullable=False, index=True)
    description = Column(Text, nullable=True)
    harga_idr = Column(BigInteger, nullable=False)
    sku = Column(String(50), nullable=False, unique=True)
    is_active = Column(Boolean, nullable=False, default=True)

    category = relationship("Category", back_populates="products")

    def __repr__(self):
        return f"<Product(name={self.name!r}, sku={self.sku!r})>"
