"use client";

import { useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { Plus } from "lucide-react";
import Link from "next/link";
import { apiFetch, ApiSlice } from "./api";
import type { IntegrationsResponse, MetricsResponse } from "./types";
import { Badge, brl, EmptyState, Eyebrow, Panel, SectionHead, Skeleton, num } from "./ui";

type Origin = "observado" | "autorrelatado" | "nao_medido";

interface Stage {
  key: string;
  label: string;
  value: number | null;
  origin: Origin;
  note: string;
  limit: string;
}

const ORIGIN: Record<Origin, { label: string; tone: "gold" | "steel" | "muted" }> = {
  observado: { label: "Observado", tone: "gold" },
  autorrelatado: { label: "Autorrelatado", tone: "steel" },
  nao_medido: { label: "Não medido", tone: "muted" },
};

const PERIODS = [7, 30, 90];

export function ResultsPanel({
  metrics,
  days,
  setDays,
  integrations,
  onToast,
}: {
  metrics: ApiSlice<MetricsResponse>;
  days: number;
  setDays: (d: number) => void;
  integrations: ApiSlice<IntegrationsResponse>;
  onToast: (m: string) => void;
}) {
  const m = metrics.data;
  const [selected, setSelected] = useState("visita");
  const [form, setForm] = useState<null | "lead" | "sale">(null);
  const [qty, setQty] = useState(1);
  const [revenue, setRevenue] = useState("");
  const [busy, setBusy] = useState(false);

  const instagram = integrations.data?.integrations.find((i) => i.provider === "meta_instagram");

  const stages: Stage[] = m
    ? [
        {
          key: "descoberta",
          label: "Descoberta",
          value: null,
          origin: "nao_medido",
          note: instagram?.is_connected ? "Instagram conectado, sem leitura de alcance nesta versão." : "Instagram profissional não conectado.",
          limit: "Alcance e impressões só existem para contas profissionais autorizadas. Concorrentes não são acessíveis pela API oficial.",
        },
        {
          key: "visita",
          label: "Visita",
          value: m.summary.page_views,
          origin: "observado",
          note: "Acessos reais à sua página (bots e testes excluídos).",
          limit: "Visita não significa interesse comercial.",
        },
        {
          key: "clique",
          label: "Clique",
          value: m.summary.total_clicks,
          origin: "observado",
          note: `${m.summary.whatsapp_clicks} WhatsApp · ${m.summary.cta_clicks} CTA · ${m.summary.other_clicks} outros. Taxa de clique: ${m.summary.ctr_percent.toFixed(1)}%.`,
          limit: "Um clique no WhatsApp indica intenção de contato, não conversa efetivada nem venda.",
        },
        {
          key: "contato",
          label: "Contato",
          value: m.summary.self_reported_leads,
          origin: "autorrelatado",
          note: "Contatos que você registrou manualmente.",
          limit: "Depende do seu registro. Sem integração com o atendimento, não é auditável.",
        },
        {
          key: "oportunidade",
          label: "Oportunidade",
          value: null,
          origin: "nao_medido",
          note: "Ainda não há instrumentação de propostas ou orçamentos.",
          limit: "Requer CRM ou registro de propostas — fora do escopo da primeira versão.",
        },
        {
          key: "venda",
          label: "Venda",
          value: m.summary.self_reported_sales,
          origin: "autorrelatado",
          note: m.summary.self_reported_revenue > 0 ? `${brl(m.summary.self_reported_revenue)} informados por você.` : "Nenhuma venda registrada no período.",
          limit: "Venda confirmada apenas por declaração. Atribuição de canal é aproximada.",
        },
      ]
    : [];

  const maxVal = Math.max(1, ...stages.map((s) => s.value ?? 0));
  const sel = stages.find((s) => s.key === selected) || stages[1];

  const submit = async () => {
    if (!form) return;
    setBusy(true);
    try {
      await apiFetch("/api/central/metrics/record", {
        method: "POST",
        body: JSON.stringify({
          metric_type: form,
          quantity: Math.max(1, qty),
          revenue: form === "sale" ? Number(revenue.replace(",", ".")) || 0 : 0,
          channel: "whatsapp",
        }),
      });
      onToast(form === "lead" ? "Contato registrado." : "Venda registrada.");
      setForm(null);
      setQty(1);
      setRevenue("");
      metrics.reload();
    } catch (e) {
      onToast((e as Error).message);
    } finally {
      setBusy(false);
    }
  };

  const review = m
    ? (() => {
        if (!m.has_sufficient_volume) {
          return { enough: false } as const;
        }
        const ctr = m.summary.ctr_percent;
        return {
          enough: true,
          manter: ctr >= 10 ? `A página converte visitas em cliques (${ctr.toFixed(1)}%). Preservar a promessa e o CTA atuais.` : null,
          corrigir: ctr < 5 ? `Há visitas, mas poucos cliques (${ctr.toFixed(1)}%). Revisar promessa e posição do CTA.` : null,
          testar: m.active_hypothesis ? `Em observação: ${m.active_hypothesis.title}.` : "Defina uma hipótese: uma única mudança na promessa ou no CTA, observada por 7 dias.",
        } as const;
      })()
    : null;

  return (
    <Panel id="results">
      <SectionHead
        eyebrow="Medir e aprender · Resultados"
        title="Da descoberta à venda"
        sub="Cada etapa declara sua origem. Onde não há medição, dizemos isso."
        aside={
          <div className="flex rounded-full border border-white/10 bg-white/[0.03] p-0.5">
            {PERIODS.map((p) => (
              <button key={p} onClick={() => setDays(p)} className={`rounded-full px-3 py-1 text-[11px] tabular-nums transition ${days === p ? "bg-[#C5A059]/20 text-[#E6C98A]" : "text-[#8A97AD] hover:text-[#F5F5F0]"}`}>
                {p}d
              </button>
            ))}
          </div>
        }
      />

      <div className="px-6 pb-6 pt-5 sm:px-7">
        {metrics.error && !m ? (
          <EmptyState tone="rose" title="Não foi possível carregar as métricas" body={metrics.error} />
        ) : !m ? (
          <div className="space-y-2">
            {[0, 1, 2, 3, 4, 5].map((i) => (
              <Skeleton key={i} className="h-10" />
            ))}
          </div>
        ) : (
          <>
            {/* Funil */}
            <ul className="space-y-1.5">
              {stages.map((s, i) => {
                const gap = s.origin === "nao_medido";
                const width = gap ? 0 : Math.max(6, ((s.value ?? 0) / maxVal) * 100);
                const active = sel?.key === s.key;
                return (
                  <li key={s.key}>
                    <button onClick={() => setSelected(s.key)} className={`grid w-full grid-cols-[88px_1fr_auto] items-center gap-3 rounded-xl border px-3 py-2 text-left transition ${active ? "border-[#C5A059]/40 bg-[#C5A059]/[0.05]" : "border-transparent hover:bg-white/[0.03]"}`}>
                      <span className="text-[12px] font-medium text-[#C9D2E3]">{s.label}</span>
                      <div className={`relative h-6 overflow-hidden rounded-md ${gap ? "border border-dashed border-white/15" : "bg-white/[0.04]"}`}>
                        {!gap && (
                          <motion.div
                            initial={{ width: 0 }}
                            animate={{ width: `${width}%` }}
                            transition={{ duration: 0.9, delay: i * 0.06, ease: [0.16, 1, 0.3, 1] }}
                            className={`h-full rounded-md ${s.origin === "observado" ? "bg-gradient-to-r from-[#8E7138] to-[#E6C98A]" : "bg-gradient-to-r from-[#4E6285] to-[#8FA6CA]"}`}
                          />
                        )}
                        {gap && <span className="absolute inset-0 flex items-center px-2.5 text-[10.5px] text-[#5B6880]">sem medição</span>}
                      </div>
                      <span className="flex items-center gap-2">
                        <span className="w-12 text-right text-[14px] font-semibold tabular-nums text-[#F5F5F0]">{gap ? "—" : num(s.value)}</span>
                        <Badge tone={ORIGIN[s.origin].tone} dashed={gap}>{ORIGIN[s.origin].label}</Badge>
                      </span>
                    </button>
                  </li>
                );
              })}
            </ul>

            <AnimatePresence mode="wait" initial={false}>
              {sel && (
                <motion.div key={sel.key} initial={{ opacity: 0, y: 6 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} transition={{ duration: 0.2 }} className="mt-3 rounded-xl border border-white/[0.06] bg-black/20 p-3.5">
                  <p className="text-[12.5px] leading-relaxed text-[#C9D2E3]">{sel.note}</p>
                  <p className="mt-1.5 text-[11.5px] leading-relaxed text-[#8A97AD]">Limite: {sel.limit}</p>
                </motion.div>
              )}
            </AnimatePresence>

            {/* Registro manual */}
            <div className="mt-3 flex flex-wrap items-center gap-2">
              <button onClick={() => setForm(form === "lead" ? null : "lead")} className={`inline-flex items-center gap-1.5 rounded-full border px-3.5 py-1.5 text-[11.5px] transition ${form === "lead" ? "border-[#7C93B8]/60 text-[#A9BBD8]" : "border-white/12 text-[#C9D2E3] hover:border-white/25"}`}>
                <Plus className="h-3 w-3" /> Registrar contato
              </button>
              <button onClick={() => setForm(form === "sale" ? null : "sale")} className={`inline-flex items-center gap-1.5 rounded-full border px-3.5 py-1.5 text-[11.5px] transition ${form === "sale" ? "border-[#7C93B8]/60 text-[#A9BBD8]" : "border-white/12 text-[#C9D2E3] hover:border-white/25"}`}>
                <Plus className="h-3 w-3" /> Registrar venda
              </button>
            </div>
            <AnimatePresence initial={false}>
              {form && (
                <motion.div initial={{ height: 0, opacity: 0 }} animate={{ height: "auto", opacity: 1 }} exit={{ height: 0, opacity: 0 }} className="overflow-hidden">
                  <div className="mt-2 flex flex-wrap items-end gap-3 rounded-xl border border-white/[0.08] bg-black/25 p-3.5">
                    <label className="text-[11px] text-[#8A97AD]">
                      Quantidade
                      <input type="number" min={1} value={qty} onChange={(e) => setQty(Number(e.target.value))} className="mt-1 block w-20 rounded-lg border border-white/10 bg-white/[0.03] px-2.5 py-1.5 text-[13px] tabular-nums text-[#F5F5F0] outline-none focus:border-[#7C93B8]/60" />
                    </label>
                    {form === "sale" && (
                      <label className="text-[11px] text-[#8A97AD]">
                        Valor total (R$)
                        <input value={revenue} onChange={(e) => setRevenue(e.target.value)} placeholder="0,00" className="mt-1 block w-28 rounded-lg border border-white/10 bg-white/[0.03] px-2.5 py-1.5 text-[13px] tabular-nums text-[#F5F5F0] outline-none focus:border-[#7C93B8]/60" />
                      </label>
                    )}
                    <button disabled={busy} onClick={submit} className="rounded-full bg-gradient-to-r from-[#E6C98A] to-[#C5A059] px-4 py-2 text-[12px] font-semibold text-[#05070D] hover:brightness-110 disabled:opacity-50">
                      Salvar
                    </button>
                    <span className="text-[10.5px] text-[#5B6880]">Fica marcado como autorrelatado.</span>
                  </div>
                </motion.div>
              )}
            </AnimatePresence>

            {/* Revisão semanal */}
            <div className="mt-6 border-t border-white/[0.06] pt-5">
              <div className="mb-3 flex items-center justify-between">
                <Eyebrow>Revisão semanal</Eyebrow>
                <span className="text-[10.5px] text-[#5B6880]">regra inicial do Marco Zero · será calibrada</span>
              </div>
              {review && !review.enough ? (
                <div className="rounded-xl border border-dashed border-white/12 bg-white/[0.02] p-4">
                  <p className="text-[12.5px] font-medium text-[#F5F5F0]">Ainda não há evidência conclusiva</p>
                  <p className="mt-1 text-[12px] leading-relaxed text-[#8A97AD]">
                    {num(m.summary.page_views)} de 30 visitas necessárias no período. Com menos que isso, qualquer conclusão seria ruído. Mantenha a publicação e volte a revisar.
                  </p>
                  <div className="mt-3 h-1 overflow-hidden rounded-full bg-white/[0.06]">
                    <div className="h-full rounded-full bg-gradient-to-r from-[#8E7138] to-[#E6C98A]" style={{ width: `${Math.min(100, (m.summary.page_views / 30) * 100)}%` }} />
                  </div>
                  {m.active_hypothesis && <p className="mt-3 text-[11.5px] text-[#A9BBD8]">Hipótese em observação: {m.active_hypothesis.title}</p>}
                </div>
              ) : review ? (
                <div className="grid gap-2 sm:grid-cols-2">
                  {[
                    { k: "Manter", v: review.manter, tone: "text-[#E6C98A]" },
                    { k: "Corrigir", v: review.corrigir, tone: "text-[#E0A29B]" },
                    { k: "Testar", v: review.testar, tone: "text-[#A9BBD8]" },
                    { k: "Abandonar", v: null, tone: "text-[#8A97AD]" },
                  ].map((c) => (
                    <div key={c.k} className="rounded-xl border border-white/[0.06] bg-black/20 p-3.5">
                      <span className={`text-[10px] font-semibold uppercase tracking-[0.2em] ${c.tone}`}>{c.k}</span>
                      <p className="mt-1.5 text-[12px] leading-relaxed text-[#9AA7BD]">{c.v || "Sem evidência suficiente para esta decisão."}</p>
                    </div>
                  ))}
                </div>
              ) : null}
            </div>

            {/* Fontes de dados */}
            <div className="mt-5 flex flex-wrap items-center gap-1.5">
              <span className="mr-1 text-[10.5px] uppercase tracking-wider text-[#5B6880]">Fontes</span>
              {(integrations.data?.integrations || []).map((i) => (
                <Badge key={i.provider} tone={i.is_connected ? "gold" : "muted"} dashed={!i.is_connected}>
                  {i.name.split(" ")[0]} · {i.is_connected ? "ativa" : "não conectada"}
                </Badge>
              ))}
              <Link href="/dashboard/integracoes" className="ml-auto text-[11px] text-[#E6C98A] hover:underline">Gerenciar conexões</Link>
            </div>
          </>
        )}
      </div>
    </Panel>
  );
}
