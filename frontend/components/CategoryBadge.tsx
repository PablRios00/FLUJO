const colors: Record<string, string> = {
  TECHNICAL_SUPPORT: "bg-blue-500/15 text-blue-300 border-blue-500/30",
  COMMERCIAL_INQUIRY: "bg-emerald-500/15 text-emerald-300 border-emerald-500/30",
  COMPLAINT: "bg-red-500/15 text-red-300 border-red-500/30",
  SPAM: "bg-gray-500/15 text-gray-300 border-gray-500/30",
  URGENT: "bg-amber-500/15 text-amber-300 border-amber-500/30",
  OTHER: "bg-violet-500/15 text-violet-300 border-violet-500/30",
};

export function CategoryBadge({ category }: { category?: string | null }) {
  const label = category || "PENDING";
  return <span className={`inline-flex rounded border px-2 py-1 text-xs font-medium ${colors[label] || "border-slate-600 bg-slate-700/30 text-slate-300"}`}>{label}</span>;
}
