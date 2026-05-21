"use client";

import { useEffect, useState } from "react";
import { Plus, Save, Trash2 } from "lucide-react";
import { api, BusinessRule } from "@/lib/api";

const categories = ["", "TECHNICAL_SUPPORT", "COMMERCIAL_INQUIRY", "COMPLAINT", "SPAM", "URGENT", "OTHER"];
const sentiments = ["", "POSITIVE", "NEUTRAL", "NEGATIVE", "VERY_NEGATIVE"];
const urgencies = ["", "LOW", "MEDIUM", "HIGH", "CRITICAL"];
const actions = ["AUTO_REPLY", "ESCALATE_HUMAN", "CREATE_TICKET", "UPDATE_CRM", "IGNORE"];

export function RulesEditor() {
  const [rules, setRules] = useState<BusinessRule[]>([]);
  const [draft, setDraft] = useState<Partial<BusinessRule>>({ name: "", description: "", action_type: "AUTO_REPLY", priority: 10, condition_keywords: [], is_active: true });

  async function refresh() {
    setRules(await api.getRules());
  }

  useEffect(() => {
    refresh().catch(() => undefined);
  }, []);

  async function save() {
    await api.createRule({ ...draft, condition_keywords: draft.condition_keywords || [] });
    setDraft({ name: "", description: "", action_type: "AUTO_REPLY", priority: 10, condition_keywords: [], is_active: true });
    refresh();
  }

  async function toggle(rule: BusinessRule) {
    await api.updateRule(rule.id, { ...rule, is_active: !rule.is_active });
    refresh();
  }

  async function remove(id: string) {
    await api.deleteRule(id);
    refresh();
  }

  return (
    <div className="space-y-6">
      <div className="panel rounded p-5">
        <div className="mb-4 flex items-center gap-2 text-white"><Plus size={18} /> Nueva regla</div>
        <div className="grid gap-3 md:grid-cols-4">
          <input className="rounded border border-slate-700 bg-slate-950 px-3 py-2 text-sm" placeholder="Nombre" value={draft.name || ""} onChange={(e) => setDraft({ ...draft, name: e.target.value })} />
          <select className="rounded border border-slate-700 bg-slate-950 px-3 py-2 text-sm" value={draft.condition_category || ""} onChange={(e) => setDraft({ ...draft, condition_category: e.target.value || null })}>{categories.map((x) => <option key={x} value={x}>{x || "Categoría opcional"}</option>)}</select>
          <select className="rounded border border-slate-700 bg-slate-950 px-3 py-2 text-sm" value={draft.condition_sentiment || ""} onChange={(e) => setDraft({ ...draft, condition_sentiment: e.target.value || null })}>{sentiments.map((x) => <option key={x} value={x}>{x || "Sentimiento opcional"}</option>)}</select>
          <select className="rounded border border-slate-700 bg-slate-950 px-3 py-2 text-sm" value={draft.condition_urgency || ""} onChange={(e) => setDraft({ ...draft, condition_urgency: e.target.value || null })}>{urgencies.map((x) => <option key={x} value={x}>{x || "Urgencia opcional"}</option>)}</select>
          <input className="rounded border border-slate-700 bg-slate-950 px-3 py-2 text-sm md:col-span-2" placeholder="Palabras clave separadas por coma" onChange={(e) => setDraft({ ...draft, condition_keywords: e.target.value.split(",").map((x) => x.trim()) })} />
          <select className="rounded border border-slate-700 bg-slate-950 px-3 py-2 text-sm" value={draft.action_type} onChange={(e) => setDraft({ ...draft, action_type: e.target.value })}>{actions.map((x) => <option key={x}>{x}</option>)}</select>
          <input type="number" className="rounded border border-slate-700 bg-slate-950 px-3 py-2 text-sm" value={draft.priority || 10} onChange={(e) => setDraft({ ...draft, priority: Number(e.target.value) })} />
        </div>
        <div className="mt-4 rounded bg-slate-950/70 p-3 text-sm text-slate-300">Si {draft.condition_category || "cualquier categoría"} + {draft.condition_urgency || "cualquier urgencia"} entonces {draft.action_type}</div>
        <button onClick={save} className="mt-4 inline-flex items-center gap-2 rounded bg-cyan-400 px-3 py-2 text-sm font-medium text-slate-950"><Save size={16} /> Guardar regla</button>
      </div>
      <div className="panel overflow-hidden rounded">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-900 text-xs uppercase text-slate-500"><tr><th className="p-3">Regla</th><th>Condiciones</th><th>Acción</th><th>Prioridad</th><th></th></tr></thead>
          <tbody>
            {rules.map((rule) => (
              <tr key={rule.id} className="border-t border-slate-800">
                <td className="p-3 text-white">{rule.name}<div className="text-xs text-slate-500">{rule.is_active ? "Activa" : "Pausada"}</div></td>
                <td className="text-slate-400">{[rule.condition_category, rule.condition_sentiment, rule.condition_urgency, ...(rule.condition_keywords || [])].filter(Boolean).join(" · ") || "Todas"}</td>
                <td>{rule.action_type}</td>
                <td>{rule.priority}</td>
                <td className="flex gap-2 p-3"><button onClick={() => toggle(rule)} className="rounded border border-slate-700 px-2 py-1">{rule.is_active ? "Pausar" : "Activar"}</button><button onClick={() => remove(rule.id)} className="rounded border border-red-800 px-2 py-1 text-red-300"><Trash2 size={14} /></button></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
