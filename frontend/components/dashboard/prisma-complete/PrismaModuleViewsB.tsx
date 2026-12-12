"use client";

import React from "react";
import Link from "next/link";
import { ArrowRight, CheckCircle2, Compass, PenTool, Target } from "lucide-react";
import { Panel } from "@/components/dashboard/marco-zero/ui";
import type { PrismaCompleteModulesPayload } from "./types";

function renderItemLabel(item: Record<string, any> | string): string {
  if (typeof item === "string") return item;
  return item.title || item.cep || item.name || item.hook || item.action || item.trigger || JSON.stringify(item);
}

export function Module4FunnelView({
  m4,
}: {
  m4: PrismaCompleteModulesPayload["modules"]["m4_funnel_and_ceps"];
}) {
  return (
    <div className="space-y-5">
      <Panel variant="default">
        <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)] flex items-center gap-1.5 mb-3">
          <Compass className="w-3.5 h-3.5" /> Gatilhos de Entrada na Categoria (CEPs · Ehrenberg-Bass)
        </span>
        {m4.category_entry_points.length === 0 ? (
          <p className="text-xs text-[var(--mz-muted)]">Nenhum CEP mapeado neste estudo.</p>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {m4.category_entry_points.map((cep, idx) => (
              <div
                key={idx}
                className="p-3.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-1"
              >
                <span className="font-mono text-[9.5px] font-bold uppercase text-[#131E34]">
                  CEP #{idx + 1}
                </span>
                <p className="text-xs font-bold text-[var(--mz-text)]">{renderItemLabel(cep)}</p>
                {typeof cep === "object" && cep.trigger && (
                  <p className="text-[11px] text-[var(--mz-muted)]">Gatilho: {cep.trigger}</p>
                )}
              </div>
            ))}
          </div>
        )}
      </Panel>

      <Panel variant="default">
        <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)] block mb-2">
          Ativos Distintivos da Marca
        </span>
        <div className="flex flex-wrap gap-2">
          {m4.distinctive_assets.length === 0 ? (
            <span className="text-xs text-[var(--mz-muted)]">
              Defina paleta, assinatura visual e bordão no Estúdio.
            </span>
          ) : (
            m4.distinctive_assets.map((asset, i) => (
              <span
                key={i}
                className="px-3 py-1.5 rounded-xl bg-[#EFEBE0] border border-[#C7A86F] text-xs font-semibold text-[#3E2B1D]"
              >
                {renderItemLabel(asset)}
              </span>
            ))
          )}
        </div>
      </Panel>
    </div>
  );
}

export function Module5EditorialView({
  m5,
}: {
  m5: PrismaCompleteModulesPayload["modules"]["m5_editorial_and_topics"];
}) {
  return (
    <div className="space-y-5">
      <div className="p-4 rounded-2xl bg-[#131E34] text-[#EFEBE0] flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <span className="font-mono text-[10px] font-bold uppercase text-[#C7A86F] block">
            Regra do Estúdio 50/50 · Mix {m5.editorial_ratio.brand_building_pct}/
            {m5.editorial_ratio.commercial_activation_pct}
          </span>
          <p className="text-xs mt-1 leading-relaxed opacity-90">{m5.studio_50_50_rule}</p>
        </div>
        <Link
          href="/dashboard/copywriter"
          className="shrink-0 px-3.5 py-2 rounded-xl bg-[#C7A86F] text-[#090909] text-xs font-bold inline-flex items-center gap-1.5"
        >
          <PenTool className="w-3.5 h-3.5" /> Abrir Copywriter
        </Link>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Panel variant="default">
          <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)] block mb-3">
            Territórios Editoriais
          </span>
          <div className="space-y-2">
            {m5.editorial_territories.map((t, i) => (
              <div
                key={i}
                className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]"
              >
                <p className="text-xs font-bold text-[var(--mz-text)]">{renderItemLabel(t)}</p>
                {typeof t === "object" && (t.angle || t.hook) && (
                  <p className="text-[11px] text-[var(--mz-muted)] mt-0.5">{t.angle || t.hook}</p>
                )}
              </div>
            ))}
          </div>
        </Panel>

        <Panel variant="default">
          <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)] block mb-3">
            Banco de Pautas ({m5.topic_bank.length})
          </span>
          <div className="space-y-2 max-h-80 overflow-y-auto pr-1">
            {m5.topic_bank.length === 0 ? (
              <p className="text-xs text-[var(--mz-muted)]">
                Gere o plano no Estúdio para desdobrar as 24+ pautas do trimestre.
              </p>
            ) : (
              m5.topic_bank.map((topic, idx) => {
                const title = renderItemLabel(topic);
                return (
                  <div
                    key={idx}
                    className="p-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] flex items-center justify-between gap-2"
                  >
                    <span className="text-xs font-medium text-[var(--mz-text)] truncate">
                      {idx + 1}. {title}
                    </span>
                    <Link
                      href={`/dashboard/conteudo?pauta=${encodeURIComponent(title)}`}
                      className="shrink-0 text-[11px] font-bold text-[var(--mz-gold-text)] inline-flex items-center gap-1"
                    >
                      Produzir <ArrowRight className="w-3 h-3" />
                    </Link>
                  </div>
                );
              })
            )}
          </div>
        </Panel>
      </div>
    </div>
  );
}

export function Module6ActionView({
  m6,
}: {
  m6: PrismaCompleteModulesPayload["modules"]["m6_action_and_goals"];
}) {
  return (
    <div className="space-y-5">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Panel variant="default">
          <span className="font-mono text-[10px] font-bold uppercase text-[#131E34] flex items-center gap-1.5 mb-2">
            <Target className="w-3.5 h-3.5 text-[#C7A86F]" /> Construção de Marca (Sharp &amp; Romaniuk)
          </span>
          <ul className="space-y-1.5 text-xs text-[var(--mz-text)]">
            {m6.dual_horizon_goals_framework.long_term_brand.map((g, i) => (
              <li key={i} className="flex items-center gap-2">
                <CheckCircle2 className="w-3.5 h-3.5 text-[#C7A86F] shrink-0" />
                <span>{g}</span>
              </li>
            ))}
          </ul>
        </Panel>

        <Panel variant="default">
          <span className="font-mono text-[10px] font-bold uppercase text-[#3E2B1D] flex items-center gap-1.5 mb-2">
            <Target className="w-3.5 h-3.5 text-[#C7A86F]" /> Ativação Comercial (Resposta Direta)
          </span>
          <ul className="space-y-1.5 text-xs text-[var(--mz-text)]">
            {m6.dual_horizon_goals_framework.short_term_activation.map((g, i) => (
              <li key={i} className="flex items-center gap-2">
                <CheckCircle2 className="w-3.5 h-3.5 text-[#C7A86F] shrink-0" />
                <span>{g}</span>
              </li>
            ))}
          </ul>
        </Panel>
      </div>

      <Panel variant="default">
        <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)] block mb-3">
          Prioridades de Execução
        </span>
        <div className="space-y-2">
          {m6.horizon_priorities.length === 0 ? (
            <p className="text-xs text-[var(--mz-muted)]">
              Conecte este estudo ao Plano de 4 Horizontes no Estúdio para acompanhar metas diárias.
            </p>
          ) : (
            m6.horizon_priorities.map((act, i) => (
              <div
                key={i}
                className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
              >
                {renderItemLabel(act)}
              </div>
            ))
          )}
        </div>
      </Panel>
    </div>
  );
}
