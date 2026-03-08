"""
Data Generator - Agentes e rede social sintéticos.

Usa Faker para atributos demográficos e gera rede de conexões
(friends, influencers, family) para influência social.
"""

from __future__ import annotations

import random
from typing import Any

from faker import Faker

from backend.agent_model import (
    CONNECTION_FAMILY,
    CONNECTION_FRIENDS,
    CONNECTION_INFLUENCERS,
    Consumer,
    INTEREST_CATEGORIES,
    PERSONALITIES,
)
from backend.market_model import Product

fake = Faker("pt_BR")


def generate_consumers(
    n: int,
    seed: int | None = None,
    income_scale: float = 1.0,
    profile: dict[str, Any] | None = None,
) -> list[Consumer]:
    """
    Gera n consumidores. Se profile for passado, usa faixas e opções definidas;
    caso contrário usa padrões (idade 18-70, renda variada, etc.).
    profile pode ter: age_min, age_max, income_min, income_max, expense_ratio_min,
    expense_ratio_max, interests (lista ou None=todas), personalities (lista ou None=todas).
    """
    if seed is not None:
        Faker.seed(seed)
        random.seed(seed)

    p = profile or {}
    age_min = int(p.get("age_min", 18))
    age_max = int(p.get("age_max", 70))
    income_min = float(p.get("income_min", 1200))
    income_max = float(p.get("income_max", 15000))
    expense_ratio_min = float(p.get("expense_ratio_min", 0.4))
    expense_ratio_max = float(p.get("expense_ratio_max", 0.75))
    interests_pool = p.get("interests")
    if interests_pool is not None and len(interests_pool) == 0:
        interests_pool = list(INTEREST_CATEGORIES)
    elif interests_pool is None:
        interests_pool = list(INTEREST_CATEGORIES)
    personalities_pool = p.get("personalities")
    if personalities_pool is not None and len(personalities_pool) == 0:
        personalities_pool = list(PERSONALITIES)
    elif personalities_pool is None:
        personalities_pool = list(PERSONALITIES)

    consumers = []
    for i in range(n):
        age = random.randint(age_min, age_max)
        income = income_min + (income_max - income_min) * random.random()
        income *= income_scale * random.uniform(0.85, 1.15)
        income = max(0.01, round(income, 2))
        re = random.uniform(expense_ratio_min, expense_ratio_max)
        monthly_expenses = income * re
        budget = max(0, income - monthly_expenses) * random.uniform(0.2, 0.8)

        num_interests = random.randint(1, min(4, len(interests_pool)))
        interests = random.sample(list(interests_pool), num_interests)
        personality = random.choice(personalities_pool)

        c = Consumer(
            id=i,
            age=age,
            income=round(income, 2),
            interests=interests,
            personality=personality,
            budget=round(budget, 2),
            monthly_expenses=round(monthly_expenses, 2),
            purchase_history=[],
            social_connections={CONNECTION_FRIENDS: [], CONNECTION_INFLUENCERS: [], CONNECTION_FAMILY: []},
        )
        consumers.append(c)

    return consumers


def generate_social_network(
    consumers: list[Consumer],
    avg_friends: int = 10,
    avg_family: int = 3,
    num_influencers: int = 5,
    seed: int | None = None,
) -> None:
    """
    Preenche social_connections de cada consumidor in-place.
    - friends: grafo aleatório (média avg_friends por agente)
    - family: subconjunto pequeno (avg_family)
    - influencers: num_influencers agentes que são "influenciadores"; outros os seguem
    """
    if seed is not None:
        random.seed(seed)

    n = len(consumers)
    ids = [c.id for c in consumers]

    # Friends: cada um escolhe avg_friends outros (não direcionado simplificado)
    for c in consumers:
        k = min(avg_friends, n - 1)
        others = [i for i in ids if i != c.id]
        friends = random.sample(others, min(k, len(others)))
        c.social_connections[CONNECTION_FRIENDS] = friends

    # Family: grupos pequenos (família)
    for c in consumers:
        k = min(avg_family, n - 1)
        others = [i for i in ids if i != c.id]
        family = random.sample(others, min(k, len(others)))
        c.social_connections[CONNECTION_FAMILY] = family

    # Influencers: primeiros num_influencers agentes; cada outro segue alguns deles
    influencer_ids = ids[: min(num_influencers, n)]
    for c in consumers:
        if c.id in influencer_ids:
            c.social_connections[CONNECTION_INFLUENCERS] = []
        else:
            follow = random.sample(influencer_ids, min(2, len(influencer_ids)))
            c.social_connections[CONNECTION_INFLUENCERS] = follow


def generate_product(
    product_id: int = 1,
    name: str | None = None,
    price: float = 1200.0,
    category: str = "electronics",
    brand: str = "BrandX",
    marketing_strength: float = 0.7,
    quality_score: float = 0.8,
) -> Product:
    """Gera um produto (sintético ou com parâmetros)."""
    if name is None:
        name = f"Product_{product_id}"
    return Product(
        id=product_id,
        name=name,
        price=price,
        category=category,
        brand=brand,
        marketing_strength=min(1.0, max(0.0, marketing_strength)),
        quality_score=min(1.0, max(0.0, quality_score)),
    )


def generate_sample_products(count: int = 3, seed: int | None = None) -> list[Product]:
    """Gera uma lista de produtos de exemplo para competição."""
    if seed is not None:
        random.seed(seed)
    categories = list(INTEREST_CATEGORIES)[:5]
    products = []
    for i in range(count):
        products.append(
            generate_product(
                product_id=i + 1,
                name=fake.catch_phrase() if hasattr(fake, "catch_phrase") else f"Product {i+1}",
                price=round(random.uniform(200, 2000), 2),
                category=random.choice(categories),
                brand=fake.company() if hasattr(fake, "company") else f"Brand{i+1}",
                marketing_strength=random.uniform(0.3, 0.9),
                quality_score=random.uniform(0.4, 0.95),
            )
        )
    return products
