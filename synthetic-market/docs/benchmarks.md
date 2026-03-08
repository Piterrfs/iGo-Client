# Comparação com pesquisas reais de mercado

O simulador compara seus resultados com **benchmarks de pesquisas reais** para estimar uma **taxa de acertividade** aproximada.

## Critérios usados

### 1. Taxa de adoção (conversão)

- **Faixa de referência:** 0,5% a 5% da base em período curto (ex.: 30 dias).
- **Base:** Estudos de conversão por canal (First Page Sage, WebFX, etc.): canais como email 2,4–2,8%, redes sociais orgânicas 1,7–2,4%, paid social 0,9–2,1%. Para uma janela de 30 dias e população exposta, a faixa 0,5%–5% cobre cenários típicos.
- **Rogers (Diffusion of Innovations):** inovadores 2,5%, early adopters 13,5%; em janela curta a adoção tende a ficar na parte inicial da curva (1%–5%).

### 2. Proporção das compras na segunda metade do período

- **Faixa de referência:** 15% a 85% das compras na segunda metade.
- **Base:** McKinsey e outros: boca a boca influencia 20–50% das decisões de compra; WoM responde por cerca de 13% das vendas (até ~20% em categorias de maior preço). Uma impressão por WoM gera de 5x a 100x mais vendas que uma impressão por propaganda. Assim, espera-se uma parcela relevante das compras ocorrendo após a primeira metade (efeito de influência social).

### 3. Consistência da curva de adoção

- **Critério:** A curva de adopters totais por dia deve ser não decrescente (cada dia ≥ dia anterior).
- O modelo do simulador produz sempre curvas não decrescentes; o critério serve como checagem de consistência.

## Cálculo da taxa de acertividade

- **Taxa de adoção:** 100% se estiver dentro da faixa 0,5%–5%; caso contrário, score reduz conforme a distância à faixa.
- **Segunda metade:** 100% se a proporção de compras na segunda metade estiver entre 15% e 85%; caso contrário, score reduz conforme a distância a esse intervalo.
- **Curva:** 100% se for não decrescente; 0% caso contrário.

A **taxa de acertividade geral** é a média ponderada desses scores (pesos aproximados: 50% taxa de adoção, 35% segunda metade, 15% curva). Quando não há compras, a segunda metade não entra no cálculo.

## Fontes citadas (resumo)

- First Page Sage / WebFX: conversion rates by channel (0,9%–2,8%).
- Rogers, *Diffusion of Innovations*: early adopters ~16%; adoção em janela curta.
- McKinsey / PR Newswire: boca a boca 13–20% das vendas, 20–50% de influência na decisão de compra.

## Limitações

- Os benchmarks são **agregados** e variam por setor, produto e canal; a faixa 0,5%–5% é uma aproximação.
- A “taxa de acertividade” é **estimativa** e indica aderência a esses benchmarks, não precisão preditiva em um mercado específico.
- Para calibrar melhor o modelo a um mercado real, use dados próprios (pesquisa, testes A/B) e ajuste os parâmetros do simulador (perfil do cliente, produto, condições de contorno).
