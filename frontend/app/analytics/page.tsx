"use client";

import { useEffect, useMemo, useState } from "react";
import { Area, AreaChart, Cell, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api, DashboardStats } from "@/lib/api";

const palette = ["#3B82F6", "#10B981", "#EF4444", "#6B7280", "#F59E0B", "#8B5CF6"];

export default function AnalyticsPage() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  useEffect(() => {
    api.getStats().then(setStats).catch(() => undefined);
  }, []);

  const topics = useMemo(() => stats?.top_keywords?.length ? stats.top_keywords : [], [stats]);

  return (
    <div className="space-y-6 p-6">
      <header>
        <p className="text-sm uppercase tracking-widest text-cyan-300">Rendimiento</p>
        <h1 className="mt-2 text-3xl font-semibold text-white">Analiticas</h1>
      </header>
      <div className="grid gap-4 md:grid-cols-4">
        <div className="panel rounded p-4"><div className="text-slate-500">30 dias</div><div className="text-3xl text-white">{stats?.total_month ?? 0}</div></div>
        <div className="panel rounded p-4"><div className="text-slate-500">7 dias</div><div className="text-3xl text-white">{stats?.total_week ?? 0}</div></div>
        <div className="panel rounded p-4"><div className="text-slate-500">Automatizacion</div><div className="text-3xl text-white">{stats?.automation_rate ?? 0}%</div></div>
        <div className="panel rounded p-4"><div className="text-slate-500">Revision humana</div><div className="text-3xl text-white">{stats?.awaiting_human ?? 0}</div></div>
      </div>
      <div className="grid gap-6 xl:grid-cols-2">
        <div className="panel rounded p-4">
          <h2 className="mb-4 text-white">Distribucion por categoria</h2>
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={stats?.category_distribution || []} dataKey="count" nameKey="category" outerRadius={110}>
                  {(stats?.category_distribution || []).map((_, i) => <Cell key={i} fill={palette[i % palette.length]} />)}
                </Pie>
                <Tooltip contentStyle={{ background: "#0f172a", border: "1px solid #334155" }} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
        <div className="panel rounded p-4">
          <h2 className="mb-4 text-white">Evolucion diaria</h2>
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={stats?.hourly_volume || []}>
                <XAxis dataKey="hour" hide />
                <YAxis stroke="#64748b" />
                <Tooltip contentStyle={{ background: "#0f172a", border: "1px solid #334155" }} />
                <Area dataKey="count" stroke="#22d3ee" fill="#22d3ee33" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
      <div className="panel rounded p-4">
        <h2 className="mb-3 text-white">Top palabras clave</h2>
        <div className="flex flex-wrap gap-2">
          {topics.map((topic) => <span key={topic.topic} className="rounded border border-slate-700 px-3 py-1 text-sm text-slate-300">{topic.topic} <b className="text-cyan-200">{topic.count}</b></span>)}
          {!topics.length && <span className="text-sm text-slate-500">Aun no hay entidades extraidas.</span>}
        </div>
      </div>
    </div>
  );
}
