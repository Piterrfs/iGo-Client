# Como obter os valores: Prob. anúncio, Prob. avaliação, Força marketing e Qualidade

Este texto explica **de onde tirar** os números desses campos na vida real e como escolhê-los quando você não tem dado exato.

---

## Prob. ver anúncio (0–1)

**O que é:** Porção do seu público que, em média, vê pelo menos um anúncio seu **por dia** (ex.: 0,3 = 30% do público vê anúncio por dia).

**Como obter:**

- **Se você já anuncia:** use o **alcance diário (reach)** do Meta Ads, Google Ads ou da mídia que usa. Ex.: “minha campanha alcança 30% do público-alvo por dia” → use **0,3**.
- **Se ainda não anuncia:** estime com orçamento e CPM (quantas impressões por dia) ou use benchmarks do setor (ex.: 0,1–0,3 para mídia paga).
- **Regra:** 0 = ninguém vê; 1 = todo mundo vê todo dia (raro na prática).

---

## Prob. ler avaliação (0–1)

**O que é:** Chance **por dia** de o consumidor ler uma avaliação (review) do produto.

**Como obter:**

- **Site/e-commerce:** no analytics, veja qual % dos visitantes da página do produto rola até a seção de reviews ou clica em “avaliações”. Ex.: 10% leem reviews → use **0,1**.
- **Pesquisa:** pergunte “Com que frequência você lê avaliações antes de comprar?” e converta para chance por dia (ex.: “às vezes” ≈ 1–2x por semana → ~0,15 por dia).
- **Regra prática:** produtos mais caros ou técnicos costumam ter mais leitura (0,1–0,2); commodities, menos (0,05–0,1).

---

## Força marketing (0–1)

**O que é:** Escala de 0 a 1 que representa o quanto a **marca é forte** em comunicação e presença no mercado (não é orçamento em R$, e sim o efeito percebido).

**Como obter:**

- **Estimativa interna:** 0 = quase nenhuma comunicação; 0,5 = marca conhecida, mas não dominante; 0,7–0,9 = marca muito presente (top of mind, campanhas fortes).
- **Dados:** use pesquisas de awareness (ex.: “% que conhece a marca” ou “consideração de compra”) e normalize para 0–1. Ex.: 70% de awareness em um mercado competitivo → ~**0,7**.
- Pode ser um número único para o produto ou uma média entre canais (digital, TV, etc.).

---

## Qualidade (0–1)

**O que é:** Nota de **qualidade percebida ou objetiva** do produto em escala 0–1 (0 = péssimo, 1 = excelente).

**Como obter:**

- **Reviews:** converta a **nota média** de avaliações para 0–1. Ex.: 4,2 de 5 estrelas → 4,2/5 = **0,84**. Ex.: 8,5 de 10 → 0,85.
- **Testes de produto:** se tiver nota de testes (revistas, portais), normalize para 0–1 (ex.: 85/100 → 0,85).
- **Sem dado:** use 0,5 como neutro; acima de 0,7 para produtos bem avaliados; abaixo de 0,5 para produtos com muitas reclamações.

---

## Resumo

| Campo                 | Fonte principal                          | Exemplo rápido                          |
|-----------------------|-------------------------------------------|-----------------------------------------|
| Prob. ver anúncio     | Alcance diário da campanha (Meta/Google) | 30% do público/dia → 0,3                |
| Prob. ler avaliação   | Analytics da página do produto / pesquisa| 10% leem reviews → 0,1                  |
| Força marketing       | Awareness / consideração de compra       | 70% conhece a marca → ~0,7              |
| Qualidade             | Média de reviews ou testes (normalize)   | 4,2/5 estrelas → 0,84                   |

Quando não houver dado, use os valores padrão do formulário ou o botão **«Reproduzir clientes com base em estudos reais»** para preencher com números calibrados em pesquisas.
