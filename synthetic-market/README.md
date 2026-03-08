# Synthetic Market Simulator

Plataforma que simula consumidores (agentes) interagindo com produtos em um mercado virtual para testar produtos, preços e campanhas antes do lançamento real.

## Estrutura

```
synthetic-market/
├── backend/          # FastAPI + motor de simulação Python
├── frontend/         # Next.js + dashboard
├── models/
├── data/
└── docs/
```

## Backend (Python)

### Setup

```bash
cd synthetic-market
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r backend/requirements.txt
```

### Executar API

**Importante:** rodar a partir da pasta `synthetic-market` (raiz do projeto):

```bash
cd synthetic-market
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Ou:

```bash
cd synthetic-market
python -m backend.main
```

### Endpoints

- `GET  /status` — Status da API
- `POST /simulate` — Roda simulação (body: num_agents, num_days, num_products, seed)
- `GET  /results` — Último resultado
- `POST /create_product` — Cria produto

### MVP

- 1000 agentes, 1 produto, 30 dias
- Saída: total de compras, taxa de adoção, curva de adoção, market share

## Frontend

```bash
cd synthetic-market/frontend
npm install
npm run dev
```

Acesse http://localhost:3000
