"""
Market Model - Produtos e competição.

Produtos possuem preço, categoria, marca, força de marketing e qualidade.
O modelo suporta múltiplos produtos competindo no mesmo mercado.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class Product:
    """Produto no mercado."""

    id: int
    name: str
    price: float
    category: str
    brand: str
    marketing_strength: float  # 0..1
    quality_score: float  # 0..1

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "price": self.price,
            "category": self.category,
            "brand": self.brand,
            "marketing_strength": self.marketing_strength,
            "quality_score": self.quality_score,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Product":
        return cls(
            id=data["id"],
            name=data["name"],
            price=data["price"],
            category=data["category"],
            brand=data.get("brand", ""),
            marketing_strength=float(data.get("marketing_strength", 0.5)),
            quality_score=float(data.get("quality_score", 0.5)),
        )


def get_competing_products(products: list[Product], category: str | None = None) -> list[Product]:
    """Retorna produtos que competem no mesmo mercado (opcionalmente por categoria)."""
    if category is None:
        return list(products)
    return [p for p in products if p.category == category]
