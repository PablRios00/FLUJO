import Link from "next/link";
import { Clock, Mail } from "lucide-react";
import { FeedMessage } from "@/lib/api";
import { CategoryBadge } from "./CategoryBadge";

export function MessageCard({ message }: { message: FeedMessage }) {
  return (
    <Link href={`/messages/${message.id}`} className="panel block rounded p-4 transition hover:border-cyan-400/40 hover:bg-slate-900/80">
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <div className="flex items-center gap-2 text-sm text-slate-300">
            <Mail size={16} className="shrink-0 text-cyan-300" />
            <span className="truncate">{message.sender_name || message.sender_email}</span>
          </div>
          <p className="mt-1 truncate text-sm text-slate-500">{message.subject || message.sender_email}</p>
        </div>
        <CategoryBadge category={message.category} />
      </div>
      <div className="mt-4 grid grid-cols-3 gap-2 text-xs text-slate-400">
        <span>Urgencia: <b className="text-slate-200">{message.urgency || "..."}</b></span>
        <span>Acción: <b className="text-slate-200">{message.action || message.status}</b></span>
        <span className="flex items-center justify-end gap-1"><Clock size={13} />{message.processing_time_ms ?? 0} ms</span>
      </div>
    </Link>
  );
}
