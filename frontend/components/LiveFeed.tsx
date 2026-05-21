"use client";

import { useEffect, useState } from "react";
import { api, FeedMessage } from "@/lib/api";
import { getSocket } from "@/lib/socket";
import { MessageCard } from "./MessageCard";

export function LiveFeed() {
  const [messages, setMessages] = useState<FeedMessage[]>([]);

  async function refresh() {
    setMessages(await api.getRecent());
  }

  useEffect(() => {
    refresh().catch(() => undefined);
    const socket = getSocket();
    socket.on("message_completed", refresh);
    socket.on("message_received", refresh);
    socket.on("queue_update", refresh);
    return () => {
      socket.off("message_completed", refresh);
      socket.off("message_received", refresh);
      socket.off("queue_update", refresh);
    };
  }, []);

  return (
    <div className="space-y-3">
      {messages.map((message) => <MessageCard key={message.id} message={message} />)}
      {!messages.length && <div className="panel rounded p-6 text-sm text-slate-400">Esperando mensajes en tiempo real...</div>}
    </div>
  );
}
