"""
Consumer Agent Model - Synthetic Market Simulator.

Cada consumidor possui atributos demográficos, orçamento, histórico de compras
e conexões sociais. O modelo de decisão calcula probabilidade de compra com base
em interesse, marketing, influência social, sensibilidade a preço e restrição de orçamento.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np


# Tipos de conexão social
CONNECTION_FRIENDS = "friends"
CONNECTION_INFLUENCERS = "influencers"
CONNECTION_FAMILY = "family"

PERSONALITIES = ("impulsive", "cautious", "rational", "brand_loyal", "price_sensitive")
INTEREST_CATEGORIES = (
    "technology",
    "gaming",
    "fashion",
    "health",
    "travel",
    "food",
    "sports",
    "entertainment",
    "finance",
    "education",
)


@dataclass
class Consumer:
    """Agente consumidor com atributos e modelo de decisão."""

    id: int
    age: int
    income: float
    interests: list[str]
    personality: str
    budget: float
    monthly_expenses: float = 0.0
    purchase_history: list[dict[str, Any]] = field(default_factory=list)
    # social_connections: {connection_type: [agent_ids]}
    social_connections: dict[str, list[int]] = field(default_factory=dict)

    @property
    def available_budget(self) -> float:
        """Orçamento disponível (renda - despesas mensais)."""
        return max(0.0, self.income - self.monthly_expenses)

    def to_dict(self) -> dict[str, Any]:
        """Serialização para API/JSON."""
        return {
            "id": self.id,
            "age": self.age,
            "income": self.income,
            "interests": self.interests,
            "personality": self.personality,
            "budget": self.budget,
            "monthly_expenses": self.monthly_expenses,
            "available_budget": self.available_budget,
            "purchase_history": self.purchase_history,
            "social_connections": self.social_connections,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Consumer":
        """Cria Consumer a partir de dict."""
        return cls(
            id=data["id"],
            age=data["age"],
            income=data["income"],
            interests=data.get("interests", []),
            personality=data.get("personality", "rational"),
            budget=data["budget"],
            monthly_expenses=data.get("monthly_expenses", 0.0),
            purchase_history=data.get("purchase_history", []),
            social_connections=data.get("social_connections", {}),
        )


# --- Modelo de decisão ---


def interest_factor(consumer: Consumer, product_category: str, product_quality: float = 0.5) -> float:
    """
    Fator de interesse: quanto o agente se interessa pela categoria e qualidade.
    Retorno em [0, 1].
    """
    if not consumer.interests:
        return 0.3
    match = 1.0 if product_category in consumer.interests else 0.2
    return min(1.0, match * (0.5 + product_quality * 0.5))


def marketing_factor(marketing_strength: float, exposure_days: int) -> float:
    """
    Efeito do marketing (ads, reviews). Cresce com força e dias de exposição.
    Retorno em [0, 1].
    """
    # saturação com o tempo
    return min(1.0, marketing_strength * (1 - np.exp(-exposure_days / 7.0)))


def social_influence(
    num_friends_bought: int,
    num_influencers_bought: int,
    num_family_bought: int,
    weights: tuple[float, float, float] = (0.4, 0.35, 0.25),
) -> float:
    """
    Influência social: amigos, influenciadores, família que já compraram.
    Retorno em [0, 1].
    """
    # normalização suave por número de conexões que compraram
    w_f, w_i, w_a = weights
    f = min(1.0, num_friends_bought * 0.2) * w_f
    i = min(1.0, num_influencers_bought * 0.3) * w_i
    a = min(1.0, num_family_bought * 0.25) * w_a
    return f + i + a


def price_sensitivity(
    consumer: Consumer,
    product_price: float,
    personality_multiplier: float = 1.0,
) -> float:
    """
    Penalidade por preço. Quanto maior o preço em relação à renda, maior a sensibilidade.
    Retorno em [0, 1] (valor alto = mais penalidade).
    """
    if consumer.income <= 0:
        return 1.0
    ratio = product_price / consumer.income
    base = min(1.0, ratio * 2.0)  # 50% da renda = sensibilidade 1
    # personalidade
    if consumer.personality == "price_sensitive":
        personality_multiplier = 1.5
    elif consumer.personality == "impulsive":
        personality_multiplier = 0.7
    elif consumer.personality == "brand_loyal":
        personality_multiplier = 0.8
    return min(1.0, base * personality_multiplier)


def budget_constraint(consumer: Consumer, product_price: float) -> float:
    """
    Restrição de orçamento. Se não pode pagar, retorna 1 (penalidade máxima).
    Se pode, retorna 0. Valores intermediários para orçamento apertado.
    """
    available = consumer.available_budget
    if available <= 0:
        return 1.0
    if product_price <= 0:
        return 0.0
    if product_price > available:
        return 1.0
    # orçamento apertado: penalidade suave
    return max(0.0, 1.0 - (available - product_price) / available) * 0.5


def purchase_probability(
    consumer: Consumer,
    product_price: float,
    product_category: str,
    product_quality: float,
    marketing_strength: float,
    exposure_days: int,
    num_friends_bought: int,
    num_influencers_bought: int,
    num_family_bought: int,
) -> float:
    """
    Probabilidade de compra no dia atual.

    purchase_probability =
        interest_factor
        + marketing_factor
        + social_influence
        - price_sensitivity
        - budget_constraint
    """
    interest = interest_factor(consumer, product_category, product_quality)
    marketing = marketing_factor(marketing_strength, exposure_days)
    social = social_influence(num_friends_bought, num_influencers_bought, num_family_bought)
    price = price_sensitivity(consumer, product_price)
    budget = budget_constraint(consumer, product_price)

    raw = interest + marketing + social - price - budget
    return float(np.clip(raw, 0.0, 1.0))


def already_owns(consumer: Consumer, product_id: int) -> bool:
    """Verifica se o consumidor já comprou este produto."""
    for p in consumer.purchase_history:
        if p.get("product_id") == product_id:
            return True
    return False
