'use client';

import { useState } from 'react';

const API_BASE = '/api';

type SimulateParams = {
  num_agents: number;
  num_days: number;
  num_products: number;
  seed: number | null;
};

type SimulationResult = {
  total_purchases: number;
  purchase_rate: number;
  purchases_per_day: Array<{ day: number; by_product: Record<number, number> }>;
  adoption_curve: Array<{ day: number; total_adopters: number }>;
  market_share: Record<number, number>;
  products: Array<{ id: number; name: string; price: number; category: string }>;
  config: { num_agents: number; num_days: number };
};

export default function DashboardPage() {
  const [params, setParams] = useState<SimulateParams>({
    num_agents: 1000,
    num_days: 30,
    num_products: 1,
    seed: 42,
  });
  const [result, setResult] = useState<SimulationResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function runSimulation() {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${API_BASE}/simulate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          num_agents: params.num_agents,
          num_days: params.num_days,
          num_products: params.num_products,
          seed: params.seed ?? undefined,
        }),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || res.statusText);
      }
      const data = await res.json();
      setResult(data);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Erro ao rodar simulação');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen p-6 md:p-10">
      <header className="mb-10">
        <h1 className="text-3xl font-bold text-slate-100 tracking-tight">
          Synthetic Market Simulator
        </h1>
        <p className="mt-2 text-slate-400">
          Simule consumidores, produtos e adoção de mercado ao longo do tempo.
        </p>
      </header>

      <section className="mb-10 rounded-xl bg-slate-800/60 border border-slate-700/60 p-6">
        <h2 className="text-lg font-semibold text-slate-200 mb-4">Parâmetros da simulação</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <label className="block">
            <span className="text-slate-400 text-sm">Agentes</span>
            <input
              type="number"
              min={10}
              max={100000}
              value={params.num_agents}
              onChange={(e) => setParams((p) => ({ ...p, num_agents: Number(e.target.value) }))}
              className="mt-1 w-full rounded-lg bg-slate-900 border border-slate-600 px-3 py-2 text-slate-100"
            />
          </label>
          <label className="block">
            <span className="text-slate-400 text-sm">Dias</span>
            <input
              type="number"
              min={1}
              max={365}
              value={params.num_days}
              onChange={(e) => setParams((p) => ({ ...p, num_days: Number(e.target.value) }))}
              className="mt-1 w-full rounded-lg bg-slate-900 border border-slate-600 px-3 py-2 text-slate-100"
            />
          </label>
          <label className="block">
            <span className="text-slate-400 text-sm">Produtos</span>
            <input
              type="number"
              min={1}
              max={100}
              value={params.num_products}
              onChange={(e) => setParams((p) => ({ ...p, num_products: Number(e.target.value) }))}
              className="mt-1 w-full rounded-lg bg-slate-900 border border-slate-600 px-3 py-2 text-slate-100"
            />
          </label>
          <label className="block">
            <span className="text-slate-400 text-sm">Seed</span>
            <input
              type="number"
              value={params.seed ?? ''}
              onChange={(e) => setParams((p) => ({ ...p, seed: e.target.value ? Number(e.target.value) : null }))}
              placeholder="opcional"
              className="mt-1 w-full rounded-lg bg-slate-900 border border-slate-600 px-3 py-2 text-slate-100"
            />
          </label>
        </div>
        <div className="mt-4 flex items-center gap-4">
          <button
            onClick={runSimulation}
            disabled={loading}
            className="rounded-lg bg-blue-600 hover:bg-blue-500 disabled:opacity-50 px-5 py-2.5 font-medium text-white transition"
          >
            {loading ? 'Simulando…' : 'Rodar simulação'}
          </button>
          {error && <p className="text-red-400 text-sm">{error}</p>}
        </div>
      </section>

      {result && (
        <>
          <section className="mb-10 grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="rounded-xl bg-slate-800/60 border border-slate-700/60 p-5">
              <p className="text-slate-400 text-sm">Total de compras</p>
              <p className="text-2xl font-bold text-slate-100 mt-1">{result.total_purchases}</p>
            </div>
            <div className="rounded-xl bg-slate-800/60 border border-slate-700/60 p-5">
              <p className="text-slate-400 text-sm">Taxa de adoção</p>
              <p className="text-2xl font-bold text-slate-100 mt-1">
                {(result.purchase_rate * 100).toFixed(2)}%
              </p>
            </div>
            <div className="rounded-xl bg-slate-800/60 border border-slate-700/60 p-5">
              <p className="text-slate-400 text-sm">Configuração</p>
              <p className="text-slate-200 mt-1">
                {result.config.num_agents} agentes × {result.config.num_days} dias
              </p>
            </div>
          </section>

          {result.adoption_curve.length > 0 && (
            <section className="mb-10 rounded-xl bg-slate-800/60 border border-slate-700/60 p-6">
              <h2 className="text-lg font-semibold text-slate-200 mb-4">Curva de adoção</h2>
              <div className="h-64 flex items-end gap-0.5">
                {result.adoption_curve.map((d, i) => {
                  const maxAdopters = Math.max(...result.adoption_curve.map((x) => x.total_adopters), 1);
                  const h = (d.total_adopters / maxAdopters) * 100;
                  return (
                    <div
                      key={d.day}
                      title={`Dia ${d.day}: ${d.total_adopters} adopters`}
                      className="flex-1 min-w-0 rounded-t bg-blue-500/80 hover:bg-blue-500 transition"
                      style={{ height: `${Math.max(2, h)}%` }}
                    />
                  );
                })}
              </div>
              <div className="mt-2 flex justify-between text-xs text-slate-500">
                <span>Dia 1</span>
                <span>Dia {result.config.num_days}</span>
              </div>
            </section>
          )}

          {Object.keys(result.market_share).length > 0 && (
            <section className="mb-10 rounded-xl bg-slate-800/60 border border-slate-700/60 p-6">
              <h2 className="text-lg font-semibold text-slate-200 mb-4">Market share</h2>
              <div className="flex flex-wrap gap-4">
                {result.products.map((p) => (
                  <div key={p.id} className="flex items-center gap-3">
                    <div
                      className="w-4 h-4 rounded"
                      style={{
                        backgroundColor: `hsl(${(p.id * 60) % 360}, 60%, 50%)`,
                      }}
                    />
                    <span className="text-slate-300">{p.name}</span>
                    <span className="text-slate-400 text-sm">
                      {((result.market_share[p.id] ?? 0) * 100).toFixed(1)}%
                    </span>
                  </div>
                ))}
              </div>
            </section>
          )}

          {result.purchases_per_day.length > 0 && (
            <section className="rounded-xl bg-slate-800/60 border border-slate-700/60 p-6">
              <h2 className="text-lg font-semibold text-slate-200 mb-4">Compras por dia</h2>
              <div className="overflow-x-auto">
                <table className="w-full text-sm text-left text-slate-300">
                  <thead>
                    <tr className="border-b border-slate-600">
                      <th className="py-2 pr-4">Dia</th>
                      {result.products.map((p) => (
                        <th key={p.id} className="py-2 pr-4">{p.name}</th>
                      ))}
                      <th className="py-2">Total</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.purchases_per_day.slice(-15).map((row) => {
                      const total = Object.values(row.by_product).reduce((a, b) => a + b, 0);
                      return (
                        <tr key={row.day} className="border-b border-slate-700/60">
                          <td className="py-1.5 pr-4">{row.day}</td>
                          {result.products.map((p) => (
                            <td key={p.id} className="py-1.5 pr-4">
                              {row.by_product[p.id] ?? 0}
                            </td>
                          ))}
                          <td className="py-1.5 font-medium">{total}</td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </section>
          )}
        </>
      )}

      {!result && !loading && (
        <div className="rounded-xl bg-slate-800/40 border border-slate-700/40 border-dashed p-12 text-center text-slate-500">
          Defina os parâmetros e clique em &quot;Rodar simulação&quot; para ver os resultados.
        </div>
      )}
    </div>
  );
}
