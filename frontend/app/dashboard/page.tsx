"use client";

import { useState } from "react";
import { ArrowLeft } from "lucide-react";
import { ExecutiveOpportunitiesHome } from "@/components/dashboard/ExecutiveOpportunitiesHome";
import { MarcoZeroBipolarView } from "@/components/dashboard/MarcoZeroBipolarView";

export default function DashboardHome() {
  const [showFullWorkspace, setShowFullWorkspace] = useState(false);

  if (showFullWorkspace) {
    return (
      <div className="space-y-4">
        <div className="flex justify-end">
          <button
            type="button"
            onClick={() => setShowFullWorkspace(false)}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl border border-[var(--mz-border)] bg-[var(--mz-surface)] text-xs font-semibold text-[var(--mz-text)] hover:border-[#8A6832]/50 transition-colors cursor-pointer"
          >
            <ArrowLeft className="w-3.5 h-3.5 text-[#8A6832]" />
            Voltar para Central de Decisões (3 Oportunidades)
          </button>
        </div>
        <MarcoZeroBipolarView />
      </div>
    );
  }

  return (
    <ExecutiveOpportunitiesHome
      onOpenFullWorkspace={() => setShowFullWorkspace(true)}
    />
  );
}
