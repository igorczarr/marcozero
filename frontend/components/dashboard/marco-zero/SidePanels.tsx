"use client";

import { useState } from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import { ArrowUpRight, Check, Copy, ExternalLink, Globe2 } from "lucide-react";
import type { ApiSlice } from "./api";
import type { MetricsResponse, TodayResponse } from "./types";
import { Badge, copyText, EmptyState, Eyebrow, Panel, SectionHead, Skeleton } from "./ui";

const PHASES = [
  { from: 1, to: 2, name: "Clareza", text: "Diagnóstico concluído, oferta organizada e plano personalizado com uma ação concreta." },
  { from: 3, to: 7, name: "Estrutura", text: "Página no ar, CTA configurado, primeira peça pronta e rastreamento validado." },
  { from: 8, to: 14, name: "Execução", text: "Publicar e registrar o que aconteceu. O Radar sugere, sem sobrecarregar." },
  { from: 15, to: 21, name: "Aprendizado", text: "Confrontar a hipótese com os dados e decidir o que manter ou alterar." },
  { from: 22, to: 30, name: "Segundo ciclo", text: "Novo teste baseado no aprendizado e revisão clara do mês." },
];

export function JourneyTimeline({ today }: { today: ApiSlice<TodayResponse> }) {
  const d = today.data;
  const day = d?.cycle.day ?? 0;
  const total = d?.cycle.total_days ?? 30;
  const current = PHASES.find((p) => day >= p.from && day <= p.to) ?? (day > total ? PHASES[PHASES.length - 1] : PHASES[0]);

  return (
    <Panel>
      <SectionHead
        eyebrow="Primeiros 30 dias"
        title="Jornada do ciclo"
        sub="O valor não depende de vender no primeiro mês, e sim de ter método."
        aside={d && <Badge tone="gold">Dia {Math.min(day, total)} de {total}</Badge>}
      />
      <div className="px-6 pb-6 pt-5 sm:px-7">
        {!d ? (
          <Skeleton className="h-40" />
        ) : (
          <>
            <div className="relative">
              <div className="absolute left-[7px] top-2 h-[calc(100%-16px)] w-px bg-white/10" />
              <motion.div className="absolute left-[7px] top-2 w-px bg-gradient-to-b from-[#E6C98A] to-[#8E7138]" initial={{ height: 0 }} animate={{ height: `${Math.min(100, (day / total) * 100)}%` }} transition={{ duration: 1.1, ease: [0.16, 1, 0.3, 1] }} style={{ maxHeight: "calc(100% - 16px)" }} />
              <ul className="space-y-4">
                {PHASES.map((p) => {
                  const done = day > p.to;
                  const active = p.name === current.name;
                  return (
                    <li key={p.name} className="relative flex gap-4 pl-0">
                      <span className={`relative z-10 mt-1 flex h-[15px] w-[15px] shrink-0 items-center justify-center rounded-full border ${done ? "border-[#C5A059] bg-[#C5A059] text-[#05070D]" : active ? "border-[#E6C98A] bg-[#0B101E] shadow-[0_0_14px_rgba(230,201,138,0.7)]" : "border-white/20 bg-[#0B101E]"}`}>
                        {done && <Check className="h-2.5 w-2.5 stroke-[3.5]" />}
                        {active && <span className="h-1.5 w-1.5 rounded-full bg-[#E6C98A]" />}
                      </span>
                      <div className={active ? "" : "opacity-60"}>
                        <div className="flex items-baseline gap-2">
                          <span className={`text-[13px] font-medium ${active ? "text-[#F5F5F0]" : "text-[#9AA7BD]"}`}>{p.name}</span>
                          <span className="text-[10.5px] tabular-nums text-[#5B6880]">dias {p.from}–{p.to}</span>
                        </div>
                        {active && <p className="mt-1 text-[12px] leading-relaxed text-[#8A97AD]">{p.text}</p>}
                      </div>
                    </li>
                  );
                })}
              </ul>
            </div>

            {d.milestones.length > 0 && (
              <div className="mt-5 border-t border-white/[0.06] pt-4">
                <Eyebrow className="!text-[#8A97AD]">Marcos do plano</Eyebrow>
                <div className="mt-2 flex flex-wrap gap-1.5">
                  {d.milestones.map((ms) => (
                    <Badge key={ms.key} tone={ms.state === "done" ? "gold" : ms.state === "current" ? "steel" : "muted"} dashed={ms.state === "upcoming"}>
                      {ms.state === "done" && <Check className="h-3 w-3" />}
                      {ms.label}
                      {ms.total > 0 && <span className="tabular-nums opacity-70"> {ms.done}/{ms.total}</span>}
                    </Badge>
                  ))}
                </div>
              </div>
            )}
          </>
        )}
      </div>
    </Panel>
  );
}

/* =========================================================================== */

export function PageConversion({ metrics }: { metrics: ApiSlice<MetricsResponse> }) {
  const m = metrics.data;
  const [copied, setCopied] = useState(false);
  const published = Boolean(m?.page_slug) && m?.page_status === "published";
  const url = typeof window !== "undefined" && m?.page_slug ? `${window.location.origin}/p/${m.page_slug}` : "";

  return (
    <Panel>
      <SectionHead eyebrow="Converter · Página" title="Destino de conversão" />
      <div className="space-y-4 px-6 pb-6 pt-4 sm:px-7">
        {!m ? (
          <Skeleton className="h-24" />
        ) : !published ? (
          <EmptyState
            title={m.page_slug ? "Página em preparação" : "Sua página ainda não foi publicada"}
            body="Enquanto a página não está no ar, não há visitas nem cliques para medir. Envie os ativos de marca e acompanhe a produção (prazo de 5 dias úteis)."
            action={
              <Link href="/dashboard/pagina" className="inline-flex items-center gap-1.5 rounded-full bg-gradient-to-r from-[#E6C98A] to-[#C5A059] px-4 py-2 text-[12px] font-semibold text-[#05070D]">
                Abrir minha página <ArrowUpRight className="h-3.5 w-3.5" />
              </Link>
            }
          />
        ) : (
          <>
            <div className="flex items-center gap-3 rounded-xl border border-white/[0.07] bg-black/20 p-3">
              <Globe2 className="h-4 w-4 shrink-0 text-[#C5A059]" />
              <span className="min-w-0 flex-1 truncate font-mono text-[12px] text-[#C9D2E3]">{url.replace(/^https?:\/\//, "")}</span>
              <button onClick={async () => { if (await copyText(url)) { setCopied(true); setTimeout(() => setCopied(false), 2000); } }} className="rounded-lg border border-white/10 p-2 text-[#8A97AD] transition hover:border-[#C5A059]/50 hover:text-[#E6C98A]" title="Copiar link">
                {copied ? <Check className="h-3.5 w-3.5" /> : <Copy className="h-3.5 w-3.5" />}
              </button>
              <a href={url} target="_blank" rel="noreferrer" className="rounded-lg border border-white/10 p-2 text-[#8A97AD] transition hover:border-[#C5A059]/50 hover:text-[#E6C98A]" title="Abrir">
                <ExternalLink className="h-3.5 w-3.5" />
              </a>
            </div>
            <div className="grid grid-cols-3 gap-2">
              {[
                { l: "Visitas", v: m.summary.page_views },
                { l: "Cliques", v: m.summary.total_clicks },
                { l: "Taxa", v: `${m.summary.ctr_percent.toFixed(1)}%` },
              ].map((x) => (
                <div key={x.l} className="rounded-xl border border-white/[0.06] bg-black/20 p-3 text-center">
                  <div className="text-[18px] font-semibold tabular-nums text-[#F5F5F0]">{typeof x.v === "number" ? x.v.toLocaleString("pt-BR") : x.v}</div>
                  <div className="text-[10px] uppercase tracking-wider text-[#5B6880]">{x.l} · {m.period_days}d</div>
                </div>
              ))}
            </div>
            <p className="text-[11px] leading-relaxed text-[#5B6880]">Medição first-party, sem cookies de terceiros. {m.honest_notice}</p>
            <Link href="/dashboard/pagina" className="inline-flex items-center gap-1 text-[12px] text-[#E6C98A] hover:underline">Editar página <ArrowUpRight className="h-3 w-3" /></Link>
          </>
        )}
      </div>
    </Panel>
  );
}
