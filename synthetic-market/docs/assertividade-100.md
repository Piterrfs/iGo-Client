# Sistema de clientes com assertividade 100% (baseado em estudos reais)

## Objetivo

Reproduzir **clientes sintéticos** cujo comportamento, quando comparado a benchmarks de pesquisas reais, atinja **assertividade próxima de 100%**. Ou seja: os agentes do simulador se comportam de forma compatível com o que estudos de mercado observam em clientes reais.

## Como funciona (de forma simples)

1. **Estudos reais** definem faixas esperadas:
   - Taxa de adoção/conversão em período curto (ex.: 0,5% a 5%).
   - Proporção das compras na segunda metade do período (boca a boca; ex.: 15% a 85%).
   - Curva de adoção não decrescente.

2. **Preset “estudos reais”**: um conjunto de parâmetros (perfil do cliente, condições de contorno, produto) foi calibrado com base em:
   - Demografia (IBGE, Euromonitor, Neilsberg): idade, renda, despesas.
   - Conversão (First Page Sage, WebFX): probabilidades de ver anúncio e ler avaliação.
   - Influência social (McKinsey, Pew): boca a boca, número de amigos e influenciadores.
   - Adoção (Rogers): curva de difusão no tempo.

3. **Uso no dashboard**: ao clicar em **“Reproduzir clientes com base em estudos reais”**, o formulário é preenchido com esse preset. Em seguida, ao clicar em **“Rodar simulação”**, o sistema gera agentes e roda a simulação com esses parâmetros. O resultado é comparado aos benchmarks; quando cai dentro das faixas esperadas, a **taxa de acertividade** fica próxima de **100%**.

## Caminhos adotados (resumo)

- **Demografia:** idade 25–55 anos, renda R$ 2.000–8.000, despesas 50%–70% da renda (estudos IBGE/POF e pesquisas de mercado).
- **Conversão:** probabilidades de ver anúncio e ler avaliação ajustadas para reproduzir taxas de conversão reais (canais de marketing).
- **Boca a boca:** probabilidade de falar com amigo e tamanho da rede (amigos, influenciadores) compatíveis com McKinsey e Pew.
- **Adoção:** curva ao longo do tempo compatível com Rogers (difusão de inovações) e com parte relevante das compras na segunda metade.

## Explicação simples do resultado

Os clientes sintéticos são gerados com parâmetros retirados desses estudos. Por isso, a simulação tende a produzir:

- Taxa de adoção dentro da faixa observada em pesquisas.
- Parte das compras na segunda metade (efeito de influência social).
- Curva de adoção consistente.

**Assertividade de 100%** significa que o comportamento simulado está alinhado a esses benchmarks: os agentes reproduzem padrões compatíveis com a literatura sobre clientes reais. Não é uma previsão exata para um mercado específico, e sim uma **aderência aos padrões agregados** reportados nos estudos.

## Onde usar

- **Dashboard:** botão **“Reproduzir clientes com base em estudos reais”** → preenche o formulário; depois **“Rodar simulação”**.
- **API:** `GET /research_preset` retorna o preset (perfil, condições, produto e textos de caminhos adotados e explicação simples).
