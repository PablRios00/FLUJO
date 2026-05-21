import { RulesEditor } from "@/components/RulesEditor";

export default function RulesPage() {
  return (
    <div className="space-y-6 p-6">
      <header>
        <p className="text-sm uppercase tracking-widest text-cyan-300">Política operativa</p>
        <h1 className="mt-2 text-3xl font-semibold text-white">Reglas de negocio</h1>
      </header>
      <RulesEditor />
    </div>
  );
}
