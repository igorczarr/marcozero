"use client";

import { useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { Check, ChevronDown, Lock } from "lucide-react";
import { apiFetch, ApiSlice } from "./api";
import type { Pillar, StrategicMapResponse } from "./types";
import { Badge, EmptyState, Eyebrow, Panel, SectionHead, shortDate, Skeleton } from "./ui";

export function StrategicMap({ map, onToast }: { map: ApiSlice<StrategicMapResponse>; onToast: (m: string) => void }) {
  const d = map.data;
  const [open, setOpen] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const review = async (p: Pillar) => {
    setBusy(true);
    try {
      await apiFetch(`/api/central/map/review/${p.slug}`, { method: "POST" });
      onToast(`“${p.title}” marcado como revisado.`);
      map.reload();
    } catch (e) {
      onToast((e as Error).message);
    } finally {
      setBusy(false);
    }
  };

  const sel = d?.pillars.find((p) => p.slug === open) || null;

  return (
    <Panel>
      <SectionHead
        eyebrow="Decidir · Mapa Estratégico"
        title="Seu mapa de crescimento"
        sub="Cinco volumes liberados ao longo do ciclo. Leia, revise e transforme em ação."
        aside={d && <Badge tone="gold">{d.reviewed_count}/{d.total_pillars} revisados</Badge>}
      />
      <div className="px-6 pb-6 pt-5 sm:px-7">
        {map.error && !d ? (
          <EmptyState tone="rose" title="Não foi possível carregar o mapa" body={map.error} />
        ) : !d ? (
          <div className="grid gap-3 sm:grid-cols-5">
            {[0, 1, 2, 3, 4].map((i) => (
              <Skeleton key={i} className="h-28" />
            ))}
          </div>
        ) : d.pillars.length === 0 ? (
          <EmptyState title="Seu mapa está sendo preparado" body="Assim que o estudo estratégico for gerado, os volumes aparecem aqui conforme são liberados." />
        ) : (
          <>
            <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
              {d.pillars.map((p, i) => {
                const active = open === p.slug;
                return (
                  <motion.button
                    key={p.slug}
                    initial={{ opacity: 0, y: 12 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: i * 0.06 }}
                    disabled={!p.is_unlocked}
                    onClick={() => setOpen(active ? null : p.slug)}
                    className={`group relative flex min-h-[132px] flex-col justify-between rounded-2xl border p-4 text-left transition ${
                      active ? "border-[#C5A059]/50 bg-[#C5A059]/[0.07]" : p.is_unlocked ? "border-white/[0.08] bg-white/[0.025] hover:border-[#C5A059]/35" : "border-dashed border-white/10 bg-transparent"
                    } disabled:cursor-not-allowed`}
                  >
                    <div className="flex items-start justify-between">
                      <span className="font-[family-name:var(--font-display)] text-[26px] leading-none text-[#C5A059]/70">{String(p.volume).padStart(2, "0")}</span>
                      {p.is_reviewed ? (
                        <span className="flex h-5 w-5 items-center justify-center rounded-full bg-[#C5A059] text-[#05070D]"><Check className="h-3 w-3 stroke-[3]" /></span>
                      ) : !p.is_unlocked ? (
                        <Lock className="h-3.5 w-3.5 text-[#5B6880]" />
                      ) : (
                        <ChevronDown className={`h-3.5 w-3.5 text-[#8A97AD] transition-transform ${active ? "rotate-180 text-[#C5A059]" : ""}`} />
                      )}
                    </div>
                    <div>
                      <p className={`text-[13px] font-medium leading-snug ${p.is_unlocked ? "text-[#F5F5F0]" : "text-[#5B6880]"}`}>{p.title}</p>
                      <p className="mt-1 text-[10.5px] text-[#5B6880]">
                        {p.is_unlocked ? (p.is_reviewed ? "Revisado" : "Disponível") : p.days_remaining > 0 ? `Libera em ${p.days_remaining} d · ${shortDate(p.unlock_date)}` : "Em breve"}
                      </p>
                    </div>
                  </motion.button>
                );
              })}
            </div>

            <AnimatePresence initial={false}>
              {sel && (
                <motion.div key={sel.slug} initial={{ height: 0, opacity: 0 }} animate={{ height: "auto", opacity: 1 }} exit={{ height: 0, opacity: 0 }} transition={{ duration: 0.34, ease: [0.16, 1, 0.3, 1] }} className="overflow-hidden">
                  <div className="mt-4 grid gap-5 rounded-2xl border border-white/[0.07] bg-black/20 p-5 md:grid-cols-[1.2fr_1fr]">
                    <div>
                      <Eyebrow>{sel.subtitle}</Eyebrow>
                      <p className="mt-2 text-[13px] leading-relaxed text-[#C9D2E3]">{sel.summary}</p>
                    </div>
                    <div>
                      <Eyebrow className="!text-[#8A97AD]">Pontos executivos</Eyebrow>
                      <ul className="mt-2 space-y-1.5">
                        {sel.executive_points.map((pt, i) => (
                          <li key={i} className="flex gap-2 text-[12.5px] leading-relaxed text-[#9AA7BD]">
                            <span className="mt-[7px] h-1 w-1 shrink-0 rounded-full bg-[#C5A059]" />
                            {pt}
                          </li>
                        ))}
                      </ul>
                      {!sel.is_reviewed && (
                        <button disabled={busy} onClick={() => review(sel)} className="mt-4 rounded-full bg-gradient-to-r from-[#E6C98A] to-[#C5A059] px-4 py-2 text-[12px] font-semibold text-[#05070D] hover:brightness-110 disabled:opacity-50">
                          Marcar como revisado
                        </button>
                      )}
                    </div>
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </>
        )}
      </div>
    </Panel>
  );
}
