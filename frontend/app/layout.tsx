import type { Metadata } from "next";
import { Activity, BarChart3, GitBranch, Inbox, ListChecks, MessageSquare } from "lucide-react";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: "FLUJO",
  description: "Sistema multiagente de automatización inteligente de procesos",
};

const nav = [
  { href: "/dashboard", label: "Dashboard", icon: Activity },
  { href: "/messages", label: "Mensajes", icon: MessageSquare },
  { href: "/queue", label: "Cola humana", icon: Inbox },
  { href: "/rules", label: "Reglas", icon: ListChecks },
  { href: "/analytics", label: "Analíticas", icon: BarChart3 },
];

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="es" className="dark">
      <body>
        <div className="min-h-screen">
          <aside className="fixed inset-y-0 left-0 hidden w-64 border-r border-slate-800 bg-slate-950/75 p-5 lg:block">
            <Link href="/" className="mb-8 flex items-center gap-3">
              <div className="grid h-10 w-10 place-items-center rounded bg-cyan-400 text-slate-950">
                <GitBranch size={22} />
              </div>
              <div>
                <div className="text-lg font-semibold tracking-wide">FLUJO</div>
                <div className="text-xs text-slate-400">Agent operations</div>
              </div>
            </Link>
            <nav className="space-y-1">
              {nav.map((item) => {
                const Icon = item.icon;
                return (
                  <Link key={item.href} href={item.href} className="flex items-center gap-3 rounded px-3 py-2 text-sm text-slate-300 hover:bg-slate-800 hover:text-white">
                    <Icon size={18} />
                    {item.label}
                  </Link>
                );
              })}
            </nav>
          </aside>
          <main className="lg:pl-64">{children}</main>
        </div>
      </body>
    </html>
  );
}
