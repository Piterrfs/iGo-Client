"""
Simulation Engine - Ciclos diários, eventos e métricas.

Fluxo:
1. Gera agentes
2. Gera rede social
3. Carrega produtos
4. Roda ciclos diários (cada dia: exposição a ads/reviews, influência social, decisão de compra)
5. Registra eventos
6. Produz métricas: compras, market share, adoção, crescimento viral
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Any

from backend.agent_model import (
    CONNECTION_FAMILY,
    CONNECTION_FRIENDS,
    CONNECTION_INFLUENCERS,
    Consumer,
    already_owns,
    purchase_probability,
)
from backend.data_generator import generate_consumers, generate_social_network
from backend.market_model import Product


@dataclass
class SimulationConfig:
    """Parâmetros da simulação."""

    num_agents: int = 1000
    num_days: int = 30
    products: list[Product] = field(default_factory=list)
    seed: int | None = None
    # probabilidade por dia de ver ad, ler review, falar com amigo
    prob_see_ad: float = 0.3
    prob_read_review: float = 0.1
    prob_talk_friend: float = 0.2
    # rede social (condições de contorno)
    avg_friends: int = 10
    avg_family: int = 3
    num_influencers: int = 5
    # perfil do cliente (None = usar padrões no data_generator)
    customer_profile: dict[str, Any] | None = None


@dataclass
class DayEvent:
    """Evento registrado em um dia."""

    day: int
    event_type: str  # "ad_exposure", "review_read", "friend_talk", "purchase", "recommend"
    agent_id: int
    product_id: int | None = None
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass
class SimulationResult:
    """Resultado agregado da simulação."""

    config: SimulationConfig
    events: list[DayEvent] = field(default_factory=list)
    purchases_per_day: list[dict[str, Any]] = field(default_factory=list)  # [{day, product_id, count}, ...]
    adoption_curve: list[dict[str, Any]] = field(default_factory=list)  # [{day, total_adopters}, ...]
    market_share: dict[int, float] = field(default_factory=dict)  # product_id -> share 0..1
    total_purchases: int = 0
    agents: list[Consumer] = field(default_factory=list)
    products: list[Product] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        rate = self.total_purchases / max(1, self.config.num_agents) if self.config.num_agents else 0
        return {
            "config": {
                "num_agents": self.config.num_agents,
                "num_days": self.config.num_days,
                "product_ids": [p.id for p in self.config.products],
                "prob_see_ad": self.config.prob_see_ad,
                "prob_read_review": self.config.prob_read_review,
                "prob_talk_friend": self.config.prob_talk_friend,
                "avg_friends": self.config.avg_friends,
                "avg_family": self.config.avg_family,
                "num_influencers": self.config.num_influencers,
            },
            "total_purchases": self.total_purchases,
            "purchase_rate": rate,
            "purchases_per_day": self.purchases_per_day,
            "adoption_curve": self.adoption_curve,
            "market_share": self.market_share,
            "products": [p.to_dict() for p in self.products],
            "explanation": _explain_result(self),
        }


def _explain_result(result: SimulationResult) -> str:
    """Gera texto explicando o resultado da simulação em português."""
    cfg = result.config
    n_agents = cfg.num_agents
    n_days = cfg.num_days
    total = result.total_purchases
    rate = (total / n_agents * 100) if n_agents else 0
    curve = result.adoption_curve
    first_half = sum(d["total_adopters"] for d in curve if d["day"] <= n_days // 2)
    second_half = total - first_half

    parts = []
    parts.append(
        f"Nesta simulação, {n_agents} consumidores foram expostos ao mercado durante {n_days} dias. "
        f"O total de compras foi de {total} unidades, o que representa uma taxa de adoção de {rate:.2f}% dos agentes."
    )
    if total == 0:
        parts.append(
            " Nenhum agente comprou. Possíveis causas: preço alto em relação à renda/orçamento, "
            "pouca exposição ao marketing (probabilidades de ver anúncio ou ler avaliação baixas), "
            "ou perfil do cliente pouco alinhado à categoria do produto."
        )
    else:
        if second_half > first_half and len(curve) > 1:
            parts.append(
                f" A adoção foi maior na segunda metade do período ({second_half} compras) do que na primeira ({first_half}), "
                "indicando efeito de influência social e boca a boca ao longo do tempo."
            )
        elif first_half >= second_half and total > 0:
            parts.append(
                f" A maior parte das compras ocorreu na primeira metade ({first_half} compras), "
                "sugerindo que o marketing e a exposição inicial tiveram peso relevante."
            )
        if result.market_share and len(result.products) > 1:
            leader = max(result.market_share.items(), key=lambda x: x[1])
            pname = next((p.name for p in result.products if p.id == leader[0]), str(leader[0]))
            parts.append(
                f" Entre os produtos, {pname} obteve a maior fatia ({leader[1]*100:.1f}% das compras)."
            )
    parts.append(
        f" As condições de contorno usadas foram: probabilidade de ver anúncio {cfg.prob_see_ad:.0%}, "
        f"de ler avaliação {cfg.prob_read_review:.0%}, de falar com amigo {cfg.prob_talk_friend:.0%}; "
        f"média de {cfg.avg_friends} amigos e {cfg.avg_family} familiares por agente, "
        f"com {cfg.num_influencers} influenciadores na rede."
    )
    return "".join(parts)


class SimulationEngine:
    """Motor de simulação por ciclos diários."""

    def __init__(self, config: SimulationConfig):
        self.config = config
        self.agents: list[Consumer] = []
        self.products: list[Product] = []
        self.events: list[DayEvent] = []
        self._exposure_days: dict[tuple[int, int], int] = {}  # (agent_id, product_id) -> days
        self._purchased: set[tuple[int, int]] = set()  # (agent_id, product_id)
        if config.seed is not None:
            random.seed(config.seed)

    def _get_exposure_days(self, agent_id: int, product_id: int) -> int:
        return self._exposure_days.get((agent_id, product_id), 0)

    def _add_exposure(self, agent_id: int, product_id: int):
        key = (agent_id, product_id)
        self._exposure_days[key] = self._exposure_days.get(key, 0) + 1

    def _count_social_bought(self, agent: Consumer, product_id: int) -> tuple[int, int, int]:
        """Retorna (friends_bought, influencers_bought, family_bought)."""
        agent_by_id = {a.id: a for a in self.agents}
        friends_bought = sum(
            1 for fid in agent.social_connections.get(CONNECTION_FRIENDS, [])
            if (fid, product_id) in self._purchased
        )
        inf_bought = sum(
            1 for fid in agent.social_connections.get(CONNECTION_INFLUENCERS, [])
            if (fid, product_id) in self._purchased
        )
        family_bought = sum(
            1 for fid in agent.social_connections.get(CONNECTION_FAMILY, [])
            if (fid, product_id) in self._purchased
        )
        return friends_bought, inf_bought, family_bought

    def setup(self) -> None:
        """Gera agentes, rede social e carrega produtos."""
        self.agents = generate_consumers(
            self.config.num_agents,
            seed=self.config.seed,
            profile=self.config.customer_profile,
        )
        generate_social_network(
            self.agents,
            avg_friends=self.config.avg_friends,
            avg_family=self.config.avg_family,
            num_influencers=min(self.config.num_influencers, max(1, self.config.num_agents // 100)),
            seed=self.config.seed,
        )
        self.products = list(self.config.products)
        if not self.products:
            from backend.data_generator import generate_product
            self.products = [generate_product(1, "Smartphone X", 1200, "electronics", "TechCo", 0.7, 0.8)]
            self.config.products = self.products
        self.events = []
        self._exposure_days = {}
        self._purchased = set()

    def run_day(self, day: int) -> list[DayEvent]:
        """Executa um dia de simulação: exposição, depois decisão de compra."""
        day_events = []

        agents_by_id = {a.id: a for a in self.agents}

        # Fase 1: exposição (ads, reviews, conversas)
        for agent in self.agents:
            for product in self.products:
                if random.random() < self.config.prob_see_ad:
                    self._add_exposure(agent.id, product.id)
                    day_events.append(
                        DayEvent(day, "ad_exposure", agent.id, product.id, {})
                    )
                if random.random() < self.config.prob_read_review:
                    self._add_exposure(agent.id, product.id)
                    day_events.append(
                        DayEvent(day, "review_read", agent.id, product.id, {})
                    )
            # conversa com amigo (pode aumentar exposição indiretamente via influência no mesmo dia)
            if random.random() < self.config.prob_talk_friend and agent.social_connections.get(CONNECTION_FRIENDS):
                fid = random.choice(agent.social_connections[CONNECTION_FRIENDS])
                for product in self.products:
                    if (fid, product.id) in self._purchased:
                        self._add_exposure(agent.id, product.id)
                        day_events.append(
                            DayEvent(day, "friend_talk", agent.id, product.id, {"friend_id": fid})
                        )
                        break

        # Fase 2: decisão de compra (um produto por agente por dia, o de maior probabilidade)
        for agent in self.agents:
            best_prob = 0.0
            best_product: Product | None = None

            for product in self.products:
                if already_owns(agent, product.id):
                    continue
                exposure = self._get_exposure_days(agent.id, product.id)
                friends_b, inf_b, family_b = self._count_social_bought(agent, product.id)
                prob = purchase_probability(
                    agent,
                    product.price,
                    product.category,
                    product.quality_score,
                    product.marketing_strength,
                    exposure,
                    friends_b,
                    inf_b,
                    family_b,
                )
                if prob > best_prob:
                    best_prob = prob
                    best_product = product

            # Decisão de compra (uma por agente por dia)
            if best_product is not None and best_prob > 0:
                if random.random() < best_prob:
                    available = agent.available_budget
                    if available >= best_product.price:
                        agent.monthly_expenses += best_product.price
                        agent.purchase_history.append({
                            "product_id": best_product.id,
                            "day": day,
                            "price": best_product.price,
                        })
                        self._purchased.add((agent.id, best_product.id))
                        day_events.append(
                            DayEvent(day, "purchase", agent.id, best_product.id, {"price": best_product.price})
                        )

        self.events.extend(day_events)
        return day_events

    def run(self) -> SimulationResult:
        """Executa todos os dias e monta o resultado."""
        self.setup()
        purchases_per_day: list[dict[str, Any]] = []
        adoption_by_day: list[dict[str, Any]] = []
        product_totals: dict[int, int] = {p.id: 0 for p in self.products}

        for day in range(1, self.config.num_days + 1):
            day_events = self.run_day(day)
            # contagem de compras por produto neste dia
            day_purchases = {p.id: 0 for p in self.products}
            for e in day_events:
                if e.event_type == "purchase" and e.product_id is not None:
                    day_purchases[e.product_id] = day_purchases.get(e.product_id, 0) + 1
                    product_totals[e.product_id] = product_totals.get(e.product_id, 0) + 1
            purchases_per_day.append({"day": day, "by_product": day_purchases})
            total_adopters = len(self._purchased)
            adoption_by_day.append({"day": day, "total_adopters": total_adopters})

        total_purchases = sum(product_totals.values())
        market_share = {}
        if total_purchases > 0:
            for pid, count in product_totals.items():
                market_share[pid] = round(count / total_purchases, 4)

        return SimulationResult(
            config=self.config,
            events=self.events,
            purchases_per_day=purchases_per_day,
            adoption_curve=adoption_by_day,
            market_share=market_share,
            total_purchases=total_purchases,
            agents=self.agents,
            products=self.products,
        )


def run_mvp(
    num_agents: int = 1000,
    num_days: int = 30,
    num_products: int = 1,
    seed: int | None = 42,
) -> SimulationResult:
    """Executa simulação MVP: 1000 agentes, 1 produto, 30 dias."""
    from backend.data_generator import generate_product, generate_sample_products
    if num_products <= 1:
        products = [generate_product(1, "Smartphone X", 1200, "electronics", "TechCo", 0.7, 0.8)]
    else:
        products = generate_sample_products(num_products, seed=seed)
    config = SimulationConfig(
        num_agents=num_agents,
        num_days=num_days,
        products=products,
        seed=seed,
    )
    engine = SimulationEngine(config)
    return engine.run()


def run_simulation(
    num_agents: int,
    num_days: int,
    seed: int | None,
    products: list[Product],
    customer_profile: dict[str, Any] | None = None,
    boundary: dict[str, Any] | None = None,
) -> SimulationResult:
    """
    Executa simulação com perfil do cliente, produtos e condições de contorno customizados.
    boundary: prob_see_ad, prob_read_review, prob_talk_friend, avg_friends, avg_family, num_influencers.
    """
    b = boundary or {}
    config = SimulationConfig(
        num_agents=num_agents,
        num_days=num_days,
        products=products,
        seed=seed,
        prob_see_ad=float(b.get("prob_see_ad", 0.3)),
        prob_read_review=float(b.get("prob_read_review", 0.1)),
        prob_talk_friend=float(b.get("prob_talk_friend", 0.2)),
        avg_friends=int(b.get("avg_friends", 10)),
        avg_family=int(b.get("avg_family", 3)),
        num_influencers=int(b.get("num_influencers", 5)),
        customer_profile=customer_profile,
    )
    engine = SimulationEngine(config)
    return engine.run()
