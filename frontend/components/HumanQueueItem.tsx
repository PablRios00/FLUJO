"use client";

import { CheckCircle2 } from "lucide-react";
import { api, MessageSummary } from "@/lib/api";
import { CategoryBadge } from "./CategoryBadge";

export function HumanQueueItem({ message, onDone }: { message: MessageSummary; onDone: () => void }) {
  async function resolve() {
    await api.feedback(message.id, { corrected_category: "OTHER", feedback_note: "Revisado manualmente desde la cola.", reviewed_by: "dashboard" });
    onDone();
  }

  return (
    <div className="panel rounded p-4">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <div className="font-medium text-white">{message.sender_name || message.sender_email}</div>
          <div className="mt-1 max-w-2xl text-sm text-slate-400">{message.raw_content}</div>
        </div>
        <CategoryBadge category={message.category} />
      </div>
      <button onClick={resolve} className="mt-4 inline-flex items-center gap-2 rounded bg-cyan-400 px-3 py-2 text-sm font-medium text-slate-950 hover:bg-cyan-300">
        <CheckCircle2 size={16} /> Resolver
      </button>
    </div>
  );
}
