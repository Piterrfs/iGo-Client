"""
Comparação do simulador com benchmarks de pesquisas reais de mercado.

Fontes utilizadas (resumo):
- Taxas de conversão por canal: 0,9% a 2,8% (paid social, email, organic social).
- Rogers (Diffusion of Innovations): Inovadores 2,5%, Early Adopters 13,5%;
  em período curto (ex.: 30 dias) adoção típica na faixa "early" ~1% a 5%.
- McKinsey: boca a boca influencia 20-50% das compras; WoM responde por ~13% das vendas
  (até ~20% em categorias de maior preço).
- Impressão por WoM gera 5x a 100x mais vendas que impressão por propaganda.

Usamos esses intervalos para definir faixas "esperadas" e calculamos uma
taxa de acertividade aproximada comparando a saída do modelo com essas faixas.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


# --- Benchmarks baseados em pesquisas reais ---

# Taxa de adoção (conversão) em período curto: canais de marketing reais
# (First Page Sage, WebFX, etc.): conversão típica 0,9% a 2,8%. Para 30 dias
# e população exposta, consideramos faixa ampliada 0,5% a 5%.
PURCHASE_RATE_MIN = 0.005   # 0,5%
PURCHASE_RATE_MAX = 0.05    # 5%

# Rogers: early adopters + innovators ≈ 16% no longo prazo; em janela curta
# (30 dias) esperamos menos — faixa de 1% a 5% da base como "razoável".
EARLY_ADOPTION_RATE_MIN = 0.01   # 1%
EARLY_ADOPTION_RATE_MAX = 0.05   # 5%

# Proporção das compras na segunda metade do período: pesquisa indica que
# WoM influencia 20-50% das decisões e que parte das vendas vem depois
# da exposição inicial. Esperamos entre 15% e 85% das compras na 2ª metade
# (não tudo no primeiro dia, não tudo no último).
SECOND_HALF_SHARE_MIN = 0.15
SECOND_HALF_SHARE_MAX = 0.85

# Curva de adoção deve ser não decrescente (cada dia >= dia anterior).
# No modelo isso sempre vale; usamos como critério de consistência.


@dataclass
class BenchmarkComparison:
    """Resultado da comparação com benchmarks reais."""

    purchase_rate_score: float  # 0..1
    purchase_rate_in_range: bool
    purchase_rate_expected: str
    second_half_score: float
    second_half_in_range: bool
    second_half_observed: float | None
    curve_consistent: bool
    overall_accuracy: float  # 0..1, taxa de acertividade estimada
    summary: str
    sources: list[str] = field(default_factory=list)


def compare_to_benchmarks(result_dict: dict[str, Any]) -> BenchmarkComparison:
    """
    Compara o resultado da simulação (em formato dict) com benchmarks de pesquisa.
    Retorna scores por critério e uma taxa de acertividade geral (0 a 1).
    """
    n_agents = result_dict.get("config", {}).get("num_agents") or 1
    n_days = result_dict.get("config", {}).get("num_days") or 30
    total_purchases = result_dict.get("total_purchases", 0)
    purchase_rate = result_dict.get("purchase_rate") or 0.0
    adoption_curve = result_dict.get("adoption_curve") or []

    # 1) Taxa de adoção dentro da faixa esperada (pesquisas: ~0,9%-2,8% conversão; 30d ~1-5%)
    purchase_rate_in_range = PURCHASE_RATE_MIN <= purchase_rate <= PURCHASE_RATE_MAX
    if purchase_rate <= 0:
        purchase_rate_score = 0.0
    elif purchase_rate_in_range:
        purchase_rate_score = 1.0
    else:
        # Distância ao intervalo: penalizar suavemente
        if purchase_rate < PURCHASE_RATE_MIN:
            purchase_rate_score = max(0, 1.0 - (PURCHASE_RATE_MIN - purchase_rate) / PURCHASE_RATE_MIN)
        else:
            purchase_rate_score = max(0, 1.0 - (purchase_rate - PURCHASE_RATE_MAX) / (PURCHASE_RATE_MAX + 0.02))
    purchase_rate_expected = f"Pesquisas sugerem taxa de conversão/adoção em período curto entre {PURCHASE_RATE_MIN*100:.1f}% e {PURCHASE_RATE_MAX*100:.1f}% (canais de marketing e adoção early stage)."

    # 2) Proporção das compras na segunda metade (WoM / influência social)
    second_half_observed = None
    second_half_score = 0.5  # neutro se não houver compras
    second_half_in_range = True
    if total_purchases > 0 and adoption_curve:
        mid = n_days // 2
        by_day = {d["day"]: d["total_adopters"] for d in adoption_curve}
        adopters_at_mid = by_day.get(mid)
        if adopters_at_mid is None:
            # usar último dia <= mid
            days_first = [d for d in by_day if d <= mid]
            adopters_at_mid = by_day.get(max(days_first), 0) if days_first else 0
        adopters_at_end = by_day.get(n_days, total_purchases)
        second_half_purchases = adopters_at_end - adopters_at_mid
        second_half_observed = second_half_purchases / total_purchases
        second_half_in_range = SECOND_HALF_SHARE_MIN <= second_half_observed <= SECOND_HALF_SHARE_MAX
        if second_half_in_range:
            second_half_score = 1.0
        else:
            dist = min(
                abs(second_half_observed - SECOND_HALF_SHARE_MIN),
                abs(second_half_observed - SECOND_HALF_SHARE_MAX),
            )
            second_half_score = max(0, 1.0 - dist * 2)

    # 3) Consistência da curva (não decrescente)
    curve_consistent = True
    prev = 0
    for d in sorted(adoption_curve, key=lambda x: x["day"]):
        if d["total_adopters"] < prev:
            curve_consistent = False
            break
        prev = d["total_adopters"]

    # Taxa de acertividade geral: média ponderada dos critérios
    # (peso maior para taxa de adoção e para segunda metade quando há compras)
    if total_purchases > 0:
        weights = [0.5, 0.35, 0.15]  # purchase rate, second half, curve
        scores = [purchase_rate_score, second_half_score, 1.0 if curve_consistent else 0.0]
    else:
        weights = [0.7, 0.0, 0.3]
        scores = [purchase_rate_score, 0.5, 1.0 if curve_consistent else 0.0]
    overall_accuracy = sum(w * s for w, s in zip(weights, scores)) / sum(weights)

    # Resumo em texto
    parts = []
    if purchase_rate_in_range:
        parts.append(f"A taxa de adoção ({purchase_rate*100:.2f}%) está dentro da faixa reportada em pesquisas de mercado ({PURCHASE_RATE_MIN*100:.1f}%-{PURCHASE_RATE_MAX*100:.1f}%).")
    else:
        parts.append(f"A taxa de adoção ({purchase_rate*100:.2f}%) está fora da faixa típica de conversão/adoção em período curto ({PURCHASE_RATE_MIN*100:.1f}%-{PURCHASE_RATE_MAX*100:.1f}%).")
    if total_purchases > 0 and second_half_observed is not None:
        if second_half_in_range:
            parts.append(f" A proporção de compras na segunda metade ({second_half_observed*100:.0f}%) é compatível com o papel do boca a boca (estudos indicam 20-50% de influência).")
        else:
            parts.append(f" A proporção de compras na segunda metade ({second_half_observed*100:.0f}%) difere do esperado em cenários com forte influência social (15%-85%).")
    if curve_consistent:
        parts.append(" A curva de adoção é consistente (crescimento não decrescente).")
    parts.append(f" Taxa de acertividade estimada em relação a esses benchmarks: {overall_accuracy*100:.0f}%.")

    sources = [
        "First Page Sage / WebFX: conversion rates by channel (0.9%-2.8%).",
        "Rogers, Diffusion of Innovations: early adopters ~16%; short window adoption.",
        "McKinsey / PR Newswire: word of mouth 13-20% of sales, 20-50% purchase influence.",
    ]

    return BenchmarkComparison(
        purchase_rate_score=purchase_rate_score,
        purchase_rate_in_range=purchase_rate_in_range,
        purchase_rate_expected=purchase_rate_expected,
        second_half_score=second_half_score,
        second_half_in_range=second_half_in_range,
        second_half_observed=second_half_observed,
        curve_consistent=curve_consistent,
        overall_accuracy=overall_accuracy,
        summary="".join(parts),
        sources=sources,
    )


def benchmarks_to_dict(comp: BenchmarkComparison) -> dict[str, Any]:
    """Serializa BenchmarkComparison para JSON/API."""
    return {
        "purchase_rate_score": round(comp.purchase_rate_score, 4),
        "purchase_rate_in_range": comp.purchase_rate_in_range,
        "purchase_rate_expected": comp.purchase_rate_expected,
        "second_half_score": round(comp.second_half_score, 4),
        "second_half_in_range": comp.second_half_in_range,
        "second_half_observed": round(comp.second_half_observed, 4) if comp.second_half_observed is not None else None,
        "curve_consistent": comp.curve_consistent,
        "overall_accuracy": round(comp.overall_accuracy, 4),
        "overall_accuracy_percent": round(comp.overall_accuracy * 100, 1),
        "summary": comp.summary,
        "sources": comp.sources,
    }
