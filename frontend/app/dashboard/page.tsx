"use client";

import { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { LiveFeed } from "@/components/LiveFeed";
import { MetricsGrid } from "@/components/MetricsGrid";
import { api, DashboardStats } from "@/lib/api";
import { getSocket } from "@/lib/socket";

export default function DashboardPage() {
  const [stats, setStats] = useState<DashboardStats | null>(null);

  async function refresh() {
    setStats(await api.getStats());
  }

  useEffect(() => {
    refresh().catch(() => undefined);
    const socket = getSocket();
    socket.on("message_completed", refresh);
    socket.on("queue_update", refresh);
    return () => {
      socket.off("message_completed", refresh);
      socket.off("queue_update", refresh);
    };
  }, []);

  return (
    <div className="space-y-6 p-6">
      <header>
        <p className="text-sm uppercase tracking-widest text-cyan-300">Centro de control</p>
        <h1 className="mt-2 text-3xl font-semibold text-white">Dashboard en tiempo real</h1>
      </header>
      <MetricsGrid stats={stats} />
      <section className="grid gap-6 xl:grid-cols-[1fr_420px]">
        <div className="panel rounded p-4">
          <h2 className="mb-4 font-semibold text-white">Volumen últimas 24 horas</h2>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={stats?.hourly_volume || []}>
                <CartesianGrid stroke="#1f2937" />
                <XAxis dataKey="hour" tickFormatter={(v) => new Date(v).getHours().toString()} stroke="#64748b" />
                <YAxis stroke="#64748b" />
                <Tooltip contentStyle={{ background: "#0f172a", border: "1px solid #334155" }} />
                <Line type="monotone" dataKey="count" stroke="#22d3ee" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
        <div>
          <h2 className="mb-4 font-semibold text-white">Feed vivo</h2>
          <LiveFeed />
        </div>
      </section>
      <section className="panel rounded p-4">
        <h2 className="mb-4 font-semibold text-white">Distribución por categoría</h2>
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={stats?.category_distribution || []}>
              <CartesianGrid stroke="#1f2937" />
              <XAxis dataKey="category" stroke="#64748b" />
              <YAxis stroke="#64748b" />
              <Tooltip contentStyle={{ background: "#0f172a", border: "1px solid #334155" }} />
              <Bar dataKey="count" fill="#a3e635" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </section>
    </div>
  );
}
