import { AgentResult } from "@/lib/api";
import { ConfidenceBar } from "./ConfidenceBar";

export function AgentTrace({ trace }: { trace: AgentResult[] }) {
  return (
    <div className="space-y-4">
      {trace.map((item, index) => (
        <details key={item.id} className="panel rounded p-4" open={index === 0}>
          <summary className="cursor-pointer list-none">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <div className="text-sm font-semibold text-white">{index + 1}. {item.agent_name}</div>
                <div className="text-xs text-slate-500">{item.duration_ms} ms</div>
              </div>
              <div className="w-44">
                <ConfidenceBar value={item.confidence} />
              </div>
            </div>
          </summary>
          <div className="mt-4 rounded bg-slate-950/60 p-3 text-sm text-slate-300">{item.reasoning}</div>
          <pre className="mt-3 max-h-64 overflow-auto rounded bg-slate-950 p-3 text-xs text-slate-400">{JSON.stringify(item.output_data, null, 2)}</pre>
        </details>
      ))}
    </div>
  );
}
