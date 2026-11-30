from sqlalchemy import Boolean, Column, String, Text
from sqlalchemy.orm import relationship

from .base import BaseModel


class Category(BaseModel):
    """A product category; one category can contain many products."""

    __tablename__ = "categories"

    name = Column(String(80), nullable=False, unique=True, index=True)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, nullable=False, default=True)

    products = relationship("Product", back_populates="category")

    def __repr__(self):
        return f"<Category(name={self.name!r})>"
