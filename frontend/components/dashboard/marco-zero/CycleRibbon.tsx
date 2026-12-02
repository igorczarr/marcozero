"use client";

import { motion } from "framer-motion";
import { Binoculars, Compass, Factory, MousePointerClick, LineChart } from "lucide-react";
import type { ApiSlice } from "./api";
import type { FeedsResponse, MetricsResponse, OpportunitiesResponse, TodayResponse } from "./types";
import { timeAgo } from "./ui";

const PHASES = [
  { key: "observar", label: "Observar", icon: Binoculars, target: "radar" },
  { key: "decidir", label: "Decidir", icon: Compass, target: "radar" },
  { key: "produzir", label: "Produzir", icon: Factory, target: "mission" },
  { key: "converter", label: "Converter", icon: MousePointerClick, target: "results" },
  { key: "medir", label: "Medir e aprender", icon: LineChart, target: "results" },
] as const;

function jump(id: string) {
  document.getElementById(id)?.scrollIntoView({ behavior: "smooth", block: "start" });
}

/**
 * O ciclo central do produto, alimentado só por dados reais:
 * cada etapa mostra o estado verdadeiro, nunca um número decorativo.
 */
export function CycleRibbon({
  feeds,
  opps,
  today,
  metrics,
}: {
  feeds: ApiSlice<FeedsResponse>;
  opps: ApiSlice<OpportunitiesResponse>;
  today: ApiSlice<TodayResponse>;
  metrics: ApiSlice<MetricsResponse>;
}) {
  const f = feeds.data;
  const prioritized = f ? [...f.tabs.trends, ...f.tabs.seo, ...f.tabs.news].filter((s) => s.verdict === "priorizar").length : null;
  const accepted = opps.data ? opps.data.opportunities.filter((o) => o.status === "accepted").length : null;
  const pending = opps.data ? opps.data.opportunities.filter((o) => o.status === "new").length : 0;
  const t = today.data;
  const m = metrics.data;

  const items = [
    {
      value: prioritized === null ? "…" : String(prioritized),
      unit: "sinais priorizados",
      hint: f ? `atualizado ${timeAgo(f.generated_at)}` : "coletando fontes",
      on: (prioritized ?? 0) > 0,
    },
    {
      value: accepted === null ? "…" : String(accepted),
      unit: "oportunidades aceitas",
      hint: pending > 0 ? `${pending} aguardando decisão` : "nenhuma pendente",
      on: (accepted ?? 0) > 0,
    },
    {
      value: t ? `${t.week.done}/${t.week.total}` : "…",
      unit: "missões da semana",
      hint: t?.current ? "uma prioridade em foco" : "sem missão ativa",
      on: Boolean(t && t.week.done > 0),
    },
    {
      value: m ? String(m.summary.total_clicks) : "…",
      unit: `cliques em ${m?.period_days ?? 30} dias`,
      hint: m ? (m.page_status === "published" ? `${m.summary.page_views} visitas` : "página não publicada") : "—",
      on: Boolean(m && m.summary.total_clicks > 0),
    },
    {
      value: m ? (m.active_hypothesis ? "1" : "0") : "…",
      unit: "experimento em observação",
      hint: m ? (m.has_sufficient_volume ? "volume suficiente" : "volume ainda insuficiente") : "—",
      on: Boolean(m?.active_hypothesis),
    },
  ];

  // Fase em foco: onde o cliente deve agir agora.
  const focus = t?.current ? 2 : pending > 0 ? 1 : 0;

  return (
    <nav aria-label="Ciclo de crescimento" className="relative">
      <ol className="grid grid-cols-2 gap-2.5 sm:grid-cols-3 lg:grid-cols-5">
        {PHASES.map((p, i) => {
          const Icon = p.icon;
          const it = items[i];
          const isFocus = i === focus;
          return (
            <motion.li key={p.key} initial={{ opacity: 0, y: 14 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.07, duration: 0.45, ease: [0.16, 1, 0.3, 1] }} className="relative">
              <button
                onClick={() => jump(p.target)}
                className={`group relative w-full overflow-hidden rounded-2xl border px-4 py-3.5 text-left transition-all duration-300 ${
                  isFocus
                    ? "border-[#C5A059]/50 bg-[linear-gradient(160deg,rgba(197,160,89,0.14),rgba(10,14,25,0.9))] shadow-[0_14px_40px_-18px_rgba(197,160,89,0.55)]"
                    : "border-white/[0.07] bg-[rgba(12,17,30,0.7)] hover:border-white/20"
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="flex items-center gap-2 text-[10px] font-semibold uppercase tracking-[0.2em] text-[#8A97AD]">
                    <span className="font-mono text-[#C5A059]">{String(i + 1).padStart(2, "0")}</span>
                    {p.label}
                  </span>
                  <span className="relative flex h-5 w-5 items-center justify-center">
                    {isFocus && <span className="absolute inset-0 animate-ping rounded-full bg-[#C5A059]/30" />}
                    <Icon className={`relative h-3.5 w-3.5 ${isFocus || it.on ? "text-[#E6C98A]" : "text-[#5B6880]"}`} />
                  </span>
                </div>
                <div className="mt-2.5 flex items-baseline gap-1.5">
                  <span className="font-[family-name:var(--font-display)] text-[28px] font-semibold leading-none tabular-nums text-[#F5F5F0]">{it.value}</span>
                  <span className="truncate text-[11px] text-[#8A97AD]">{it.unit}</span>
                </div>
                <p className="mt-1.5 truncate text-[10.5px] text-[#5B6880]">{it.hint}</p>
                {isFocus && <span className="absolute inset-x-4 bottom-0 h-px bg-gradient-to-r from-transparent via-[#E6C98A] to-transparent" />}
              </button>
            </motion.li>
          );
        })}
      </ol>
    </nav>
  );
}
