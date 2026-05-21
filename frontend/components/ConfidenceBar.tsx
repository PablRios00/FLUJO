export function ConfidenceBar({ value }: { value?: number }) {
  const pct = Math.round((value || 0) * 100);
  return (
    <div className="space-y-1">
      <div className="flex justify-between text-xs text-slate-400">
        <span>Confianza</span>
        <span>{pct}%</span>
      </div>
      <div className="h-2 rounded bg-slate-800">
        <div className="h-2 rounded bg-cyan-400" style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}
