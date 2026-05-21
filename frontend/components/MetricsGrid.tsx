import { DashboardStats } from "@/lib/api";

export function MetricsGrid({ stats }: { stats: DashboardStats | null }) {
  const items = [
    ["Procesados hoy", stats?.total_today ?? 0],
    ["Automatización", `${stats?.automation_rate ?? 0}%`],
    ["Tiempo medio", `${stats?.average_processing_ms ?? 0} ms`],
    ["En cola", stats?.pending_queue ?? 0],
  ];
  return (
    <div className="grid gap-4 md:grid-cols-4">
      {items.map(([label, value]) => (
        <div key={label} className="panel rounded p-4 shadow-glow">
          <div className="text-xs uppercase tracking-widest text-slate-500">{label}</div>
          <div className="mt-3 text-3xl font-semibold text-white">{value}</div>
        </div>
      ))}
    </div>
  );
}
