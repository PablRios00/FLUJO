"use client";

import { FormEvent, useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { AlertTriangle } from "lucide-react";
import { AgentTrace } from "@/components/AgentTrace";
import { CategoryBadge } from "@/components/CategoryBadge";
import { ConfidenceBar } from "@/components/ConfidenceBar";
import { api, MessageDetail } from "@/lib/api";

const categories = ["TECHNICAL_SUPPORT", "COMMERCIAL_INQUIRY", "COMPLAINT", "SPAM", "URGENT", "OTHER"];

export default function MessageDetailPage() {
  const params = useParams<{ id: string }>();
  const [message, setMessage] = useState<MessageDetail | null>(null);
  const [feedbackOpen, setFeedbackOpen] = useState(false);
  const [saved, setSaved] = useState(false);

  async function refresh() {
    setMessage(await api.getMessage(params.id));
  }

  useEffect(() => {
    refresh().catch(() => undefined);
  }, [params.id]);

  async function submitFeedback(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    await api.feedback(params.id, {
      corrected_category: form.get("corrected_category"),
      feedback_note: form.get("feedback_note"),
      reviewed_by: "dashboard",
    });
    setSaved(true);
    setFeedbackOpen(false);
    await refresh();
  }

  if (!message) return <div className="p-6 text-slate-400">Cargando mensaje...</div>;

  return (
    <div className="space-y-6 p-6">
      <header className="panel rounded p-5">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <h1 className="text-2xl font-semibold text-white">{message.subject || "Mensaje sin asunto"}</h1>
            <p className="mt-1 text-sm text-slate-400">{message.sender_name || message.sender_email} - {new Date(message.received_at).toLocaleString()}</p>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <CategoryBadge category={message.classification?.category} />
            <span className="rounded border border-slate-700 px-2 py-1 text-xs">{message.status}</span>
            <button onClick={() => setFeedbackOpen(true)} className="inline-flex items-center gap-2 rounded border border-amber-500/40 px-3 py-1 text-xs text-amber-200 hover:bg-amber-500/10">
              <AlertTriangle size={14} /> Marcar como incorrecta
            </button>
          </div>
        </div>
        {saved && <div className="mt-4 rounded border border-emerald-500/30 bg-emerald-500/10 px-3 py-2 text-sm text-emerald-200">Feedback guardado y mensaje marcado como completado.</div>}
      </header>

      <section className="panel rounded p-5">
        <h2 className="mb-3 font-semibold text-white">Contenido original</h2>
        <p className="whitespace-pre-wrap text-slate-300">{message.raw_content}</p>
      </section>

      <section>
        <h2 className="mb-3 font-semibold text-white">Proceso del agente</h2>
        <AgentTrace trace={message.agent_results || []} />
      </section>

      <section className="grid gap-6 xl:grid-cols-3">
        <div className="panel rounded p-5">
          <h2 className="mb-3 font-semibold text-white">Entidades extraidas</h2>
          <pre className="overflow-auto text-xs text-slate-300">{JSON.stringify(message.entities, null, 2)}</pre>
        </div>
        <div className="panel rounded p-5">
          <h2 className="mb-3 font-semibold text-white">Decision tomada</h2>
          <div className="text-lg text-cyan-200">{message.decision?.action_type}</div>
          <p className="mt-3 text-sm text-slate-300">{message.decision?.reasoning}</p>
          {message.decision?.rule_triggered && <div className="mt-3 text-xs text-lime-200">Regla: {message.decision.rule_triggered}</div>}
          <div className="mt-4"><ConfidenceBar value={message.decision?.confidence} /></div>
        </div>
        <div className="panel rounded p-5">
          <h2 className="mb-3 font-semibold text-white">Respuesta enviada</h2>
          <p className="whitespace-pre-wrap text-sm text-slate-300">{message.execution?.response_draft || "No se envio email automatico."}</p>
        </div>
      </section>

      {feedbackOpen && (
        <div className="fixed inset-0 z-50 grid place-items-center bg-slate-950/80 p-4">
          <form onSubmit={submitFeedback} className="panel w-full max-w-md rounded p-5 shadow-glow">
            <h2 className="text-lg font-semibold text-white">Corregir clasificacion</h2>
            <label className="mt-4 block text-sm text-slate-400">
              Categoria correcta
              <select name="corrected_category" className="mt-2 w-full rounded border border-slate-700 bg-slate-950 px-3 py-2 text-slate-100" defaultValue={message.classification?.category || "OTHER"}>
                {categories.map((category) => <option key={category} value={category}>{category}</option>)}
              </select>
            </label>
            <label className="mt-4 block text-sm text-slate-400">
              Nota
              <textarea name="feedback_note" rows={4} className="mt-2 w-full rounded border border-slate-700 bg-slate-950 px-3 py-2 text-slate-100" placeholder="Que deberia aprender el sistema..." />
            </label>
            <div className="mt-5 flex justify-end gap-2">
              <button type="button" onClick={() => setFeedbackOpen(false)} className="rounded border border-slate-700 px-3 py-2 text-sm text-slate-200">Cancelar</button>
              <button className="rounded bg-cyan-400 px-3 py-2 text-sm font-medium text-slate-950">Guardar feedback</button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
