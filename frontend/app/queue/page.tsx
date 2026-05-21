"use client";

import { useEffect, useState } from "react";
import { HumanQueueItem } from "@/components/HumanQueueItem";
import { api, MessageSummary } from "@/lib/api";

export default function QueuePage() {
  const [messages, setMessages] = useState<MessageSummary[]>([]);
  async function refresh() {
    setMessages(await api.getMessages("?status=AWAITING_HUMAN&limit=50"));
  }
  useEffect(() => {
    refresh().catch(() => undefined);
  }, []);
  return (
    <div className="space-y-6 p-6">
      <header>
        <p className="text-sm uppercase tracking-widest text-cyan-300">Revisión humana</p>
        <h1 className="mt-2 text-3xl font-semibold text-white">{messages.length} mensajes esperando</h1>
      </header>
      <div className="space-y-3">
        {messages.map((message) => <HumanQueueItem key={message.id} message={message} onDone={refresh} />)}
        {!messages.length && <div className="panel rounded p-6 text-slate-400">La cola humana está vacía.</div>}
      </div>
    </div>
  );
}
