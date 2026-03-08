"""
Synthetic Market Simulator - API FastAPI.

Endpoints:
- GET  /status
- POST /simulate
- POST /create_product
- GET  /results (último resultado)
"""

import sys
from pathlib import Path

# Garante que o pacote backend seja encontrado ao rodar da raiz do projeto
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from backend.market_model import Product
from backend.simulation_engine import run_mvp, run_simulation
from backend.market_benchmarks import compare_to_benchmarks, benchmarks_to_dict
from backend.research_calibration import research_preset_to_api

app = FastAPI(
    title="Synthetic Market Simulator API",
    description="API para simulação de mercado com agentes consumidores",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pasta de arquivos estáticos (dashboard HTML)
STATIC_DIR = Path(__file__).resolve().parent / "static"
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/dashboard.html")
def dashboard_html():
    """Serve o dashboard do simulador (mesmo padrão que mapa_engajamento.html)."""
    index = STATIC_DIR / "dashboard.html"
    if not index.exists():
        raise HTTPException(status_code=404, detail="dashboard.html não encontrado")
    return FileResponse(index)


@app.get("/")
def root():
    """Redireciona para o dashboard."""
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/dashboard.html")

# Último resultado da simulação (em memória)
_last_result: dict[str, Any] | None = None


# --- Schemas ---


class ProductInput(BaseModel):
    """Um produto para a simulação."""

    name: str = Field(..., min_length=1)
    price: float = Field(..., gt=0)
    category: str = Field(default="electronics")
    brand: str = Field(default="")
    marketing_strength: float = Field(default=0.5, ge=0, le=1)
    quality_score: float = Field(default=0.5, ge=0, le=1)


class CustomerProfileInput(BaseModel):
    """Perfil do cliente (faixas para geração dos agentes)."""

    age_min: int = Field(default=18, ge=0, le=120)
    age_max: int = Field(default=70, ge=0, le=120)
    income_min: float = Field(default=1200, ge=0)
    income_max: float = Field(default=15000, ge=0)
    expense_ratio_min: float = Field(default=0.4, ge=0, le=1)
    expense_ratio_max: float = Field(default=0.75, ge=0, le=1)
    interests: list[str] | None = Field(default=None, description="Lista de categorias; vazio = todas")
    personalities: list[str] | None = Field(default=None, description="Lista de personalidades; vazio = todas")


class BoundaryConditionsInput(BaseModel):
    """Condições de contorno da simulação."""

    prob_see_ad: float = Field(default=0.3, ge=0, le=1)
    prob_read_review: float = Field(default=0.1, ge=0, le=1)
    prob_talk_friend: float = Field(default=0.2, ge=0, le=1)
    avg_friends: int = Field(default=10, ge=0, le=500)
    avg_family: int = Field(default=3, ge=0, le=50)
    num_influencers: int = Field(default=5, ge=0, le=100)


class SimulateRequest(BaseModel):
    """Parâmetros para POST /simulate."""

    num_agents: int = Field(default=1000, ge=10, le=1_000_000)
    num_days: int = Field(default=30, ge=1, le=365)
    num_products: int = Field(default=1, ge=1, le=100, description="Usado só se products não for enviado")
    seed: int | None = Field(default=42)
    products: list[ProductInput] | None = Field(default=None, description="Produtos customizados; se vazio, gera automaticamente")
    customer_profile: CustomerProfileInput | None = Field(default=None)
    boundary: BoundaryConditionsInput | None = Field(default=None)


class CreateProductRequest(BaseModel):
    """Body para POST /create_product."""

    name: str = Field(..., min_length=1)
    price: float = Field(..., gt=0)
    category: str = Field(default="electronics")
    brand: str = Field(default="")
    marketing_strength: float = Field(default=0.5, ge=0, le=1)
    quality_score: float = Field(default=0.5, ge=0, le=1)


# --- Rotas ---


@app.get("/status")
def get_status() -> dict[str, str]:
    """Status da API."""
    return {"status": "ok", "service": "Synthetic Market Simulator API"}


def _build_profile_and_boundary(body: SimulateRequest) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    profile_dict = body.customer_profile.model_dump() if body.customer_profile else None
    if profile_dict is not None:
        if profile_dict.get("interests") is not None and len(profile_dict["interests"]) == 0:
            profile_dict["interests"] = None
        if profile_dict.get("personalities") is not None and len(profile_dict["personalities"]) == 0:
            profile_dict["personalities"] = None
    boundary_dict = body.boundary.model_dump() if body.boundary else None
    return profile_dict, boundary_dict


@app.post("/simulate")
def post_simulate(body: SimulateRequest) -> dict[str, Any]:
    """
    Executa uma simulação. Aceita perfil do cliente, produtos e condições de contorno.
    Retorna resultado com métricas e texto explicativo.
    """
    global _last_result
    try:
        profile_dict, boundary_dict = _build_profile_and_boundary(body)

        if body.products and len(body.products) > 0:
            products = [
                Product(
                    id=i + 1,
                    name=p.name,
                    price=p.price,
                    category=p.category,
                    brand=p.brand or "",
                    marketing_strength=p.marketing_strength,
                    quality_score=p.quality_score,
                )
                for i, p in enumerate(body.products)
            ]
        else:
            from backend.data_generator import generate_product, generate_sample_products
            if body.num_products <= 1:
                products = [generate_product(1, "Smartphone X", 1200, "electronics", "TechCo", 0.7, 0.8)]
            else:
                products = generate_sample_products(body.num_products, seed=body.seed)

        result = run_simulation(
            num_agents=body.num_agents,
            num_days=body.num_days,
            seed=body.seed,
            products=products,
            customer_profile=profile_dict,
            boundary=boundary_dict,
        )
        _last_result = result.to_dict()
        _last_result["benchmark_comparison"] = benchmarks_to_dict(compare_to_benchmarks(_last_result))
        preset = research_preset_to_api()
        _last_result["paths_adopted"] = preset["paths_adopted"]
        _last_result["paths_adopted_text"] = preset["paths_adopted_text"]
        _last_result["simple_explanation"] = preset["simple_explanation"]
        return _last_result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/results")
def get_results() -> dict[str, Any]:
    """Retorna o resultado da última simulação."""
    if _last_result is None:
        raise HTTPException(status_code=404, detail="Nenhuma simulação executada ainda. Use POST /simulate.")
    return _last_result


@app.post("/create_product")
def post_create_product(body: CreateProductRequest) -> dict[str, Any]:
    """
    Cria um produto (retorna o objeto; para usar em simulação customizada
    você pode estender a API para aceitar lista de produtos em /simulate).
    """
    from backend.data_generator import generate_product
    # ID provisório; em produção viria do banco
    product = generate_product(
        product_id=hash(body.name) % 100000,
        name=body.name,
        price=body.price,
        category=body.category,
        brand=body.brand or "Custom",
        marketing_strength=body.marketing_strength,
        quality_score=body.quality_score,
    )
    return product.to_dict()


@app.get("/health")
def health() -> dict[str, str]:
    """Health check."""
    return {"health": "ok"}


@app.get("/research_preset")
def get_research_preset() -> dict[str, Any]:
    """
    Retorna o preset calibrado com base em estudos reais (perfil, condições, produto)
    e os textos 'caminhos adotados' e 'explicação simples'.
    Use para preencher o formulário e reproduzir clientes com assertividade ~100%.
    """
    return research_preset_to_api()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
