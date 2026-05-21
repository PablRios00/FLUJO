"use client";

import { useEffect, useState } from "react";
import { MessageCard } from "@/components/MessageCard";
import { api, MessageSummary } from "@/lib/api";

export default function MessagesPage() {
  const [messages, setMessages] = useState<MessageSummary[]>([]);
  useEffect(() => {
    api.getMessages().then(setMessages).catch(() => undefined);
  }, []);
  return (
    <div className="space-y-6 p-6">
      <header>
        <p className="text-sm uppercase tracking-widest text-cyan-300">Historial</p>
        <h1 className="mt-2 text-3xl font-semibold text-white">Mensajes procesados</h1>
      </header>
      <div className="grid gap-3">
        {messages.map((message) => <MessageCard key={message.id} message={message} />)}
        {!messages.length && <div className="panel rounded p-6 text-slate-400">Aún no hay mensajes.</div>}
      </div>
    </div>
  );
}
