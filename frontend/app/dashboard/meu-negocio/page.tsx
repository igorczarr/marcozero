import { Suspense } from "react";
import { MeuNegocioTabs } from "@/components/dashboard/marco-zero/MeuNegocioTabs";

export const metadata = {
  title: "Meu Negócio",
  description: "Execução por etapa, dossiê estratégico em 5 volumes, ativos e telemetria real.",
};

export default function BusinessMemoryPage() {
  return (
    <Suspense fallback={<div className="py-16 text-center text-xs text-[var(--mz-muted)]">Carregando Meu Negócio...</div>}>
      <MeuNegocioTabs />
    </Suspense>
  );
}
