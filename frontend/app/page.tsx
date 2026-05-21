"use client";

import { FormEvent, useState } from "react";
import { Send } from "lucide-react";
import Link from "next/link";
import { api } from "@/lib/api";

export default function DemoFormPage() {
  const [sent, setSent] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    const form = new FormData(event.currentTarget);
    const result = await api.ingest({
      source: "form",
      sender_name: form.get("name"),
      sender_email: form.get("email"),
      subject: form.get("type"),
      raw_content: form.get("message"),
    });
    setSent(result.message_id);
    setLoading(false);
    event.currentTarget.reset();
  }

  return (
    <div className="mx-auto grid min-h-screen max-w-6xl gap-8 px-6 py-10 lg:grid-cols-[1fr_440px] lg:items-center">
      <section>
        <div className="mb-4 inline-flex rounded border border-cyan-400/30 bg-cyan-400/10 px-3 py-1 text-xs text-cyan-200">Demo pública en tiempo real</div>
        <h1 className="max-w-3xl text-5xl font-semibold leading-tight text-white md:text-7xl">FLUJO</h1>
        <p className="mt-5 max-w-2xl text-lg text-slate-300">Sistema multiagente de automatización inteligente de procesos. Envía un mensaje y observa cómo los agentes lo clasifican, extraen datos, deciden y ejecutan la acción.</p>
        <div className="mt-8 flex flex-wrap gap-3">
          <Link className="rounded bg-cyan-400 px-4 py-2 font-medium text-slate-950" href="/dashboard">Abrir dashboard</Link>
          <Link className="rounded border border-slate-700 px-4 py-2 text-slate-200" href="/messages">Ver historial</Link>
        </div>
      </section>
      <form onSubmit={submit} className="panel rounded p-5">
        <div className="mb-5 text-lg font-semibold text-white">Probar automatización</div>
        <div className="space-y-3">
          <input name="name" required className="w-full rounded border border-slate-700 bg-slate-950 px-3 py-2" placeholder="Nombre" />
          <input name="email" required type="email" className="w-full rounded border border-slate-700 bg-slate-950 px-3 py-2" placeholder="email@empresa.com" />
          <select name="type" className="w-full rounded border border-slate-700 bg-slate-950 px-3 py-2">
            <option>Problema técnico</option>
            <option>Consulta comercial</option>
            <option>Queja o reembolso</option>
            <option>Urgente</option>
          </select>
          <textarea name="message" required rows={8} className="w-full rounded border border-slate-700 bg-slate-950 px-3 py-2" placeholder="Describe el mensaje que recibirá FLUJO..." />
        </div>
        <button disabled={loading} className="mt-4 inline-flex w-full items-center justify-center gap-2 rounded bg-cyan-400 px-4 py-3 font-medium text-slate-950 disabled:opacity-60">
          <Send size={18} /> {loading ? "Enviando..." : "Enviar al flujo"}
        </button>
        {sent && <Link href={`/messages/${sent}`} className="mt-4 block text-sm text-cyan-300">Mensaje encolado: abrir detalle</Link>}
      </form>
    </div>
  );
}
