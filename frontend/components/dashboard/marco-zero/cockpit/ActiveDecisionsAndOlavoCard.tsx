"use client";

import React from "react";
import Link from "next/link";
import { ArrowRight, Calendar, Compass, KanbanSquare, PenTool, Plus, X } from "lucide-react";
import { Panel, SectionHead } from "../ui";
import { QuickDecisionForm } from "./QuickDecisionForm";
import type { BrandDecisionItem } from "./types";

export interface CockpitTaskItem {
  id: number | string;
  title: string;
  status?: string;
  due_date?: string;
  pillar?: string;
}

interface ActiveDecisionsAndOlavoCardProps {
  tenantId: number | null;
  decisions: BrandDecisionItem[];
  pillars: string[];
  pendingTasks: CockpitTaskItem[];
  hasStrategy: boolean;
  quickFormOpen: boolean;
  onToggleQuickForm: (open: boolean) => void;
  onDecisionCreated: () => Promise<void>;
}

export function ActiveDecisionsAndOlavoCard({
  tenantId,
  decisions,
  pillars,
  pendingTasks,
  hasStrategy,
  quickFormOpen,
  onToggleQuickForm,
  onDecisionCreated,
}: ActiveDecisionsAndOlavoCardProps) {
  return (
    <Panel id="decisoes-ativas" variant="default">
      <SectionHead
        eyebrow="Direção & Execução"
        title="Decisões Ativas & Estúdio Olavo"
        subtitle="O que comanda a comunicação desta semana e o que já está engatilhado para gravar ou publicar."
        right={
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => onToggleQuickForm(!quickFormOpen)}
              className="mz-btn-secondary inline-flex items-center gap-1.5 px-3.5 py-1.5 text-xs font-semibold cursor-pointer"
            >
              {quickFormOpen ? (
                <>
                  <X className="w-3.5 h-3.5" /> Fechar
                </>
              ) : (
                <>
                  <Plus className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" /> Nova Decisão
                </>
              )}
            </button>
            <Link
              href="/dashboard/conteudo"
              className="mz-btn-primary inline-flex items-center gap-1.5 px-3.5 py-1.5 text-xs font-bold"
            >
              <PenTool className="w-3.5 h-3.5 text-[var(--mz-action-accent)]" /> Abrir Estúdio
            </Link>
          </div>
        }
      />

      {quickFormOpen && (
        <QuickDecisionForm
          tenantId={tenantId}
          onCancel={() => onToggleQuickForm(false)}
          onCreated={async () => {
            onToggleQuickForm(false);
            await onDecisionCreated();
          }}
        />
      )}

      <div className="space-y-6 pt-1">
        {/* SEÇÃO 1: DECISÕES QUE COMANDAM O CICLO */}
        <div className="pb-5 border-b border-[var(--mz-rule-subtle)] space-y-3">
          <div className="flex items-center justify-between gap-2">
            <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-muted)]">
              Decisões que Comandam o Ciclo ({decisions.length})
            </span>
            <Link
              href="/dashboard/meu-negocio"
              className="inline-flex items-center gap-1 text-xs font-bold text-[var(--mz-gold-text)] hover:text-[var(--mz-text)]"
            >
              <Compass className="w-3.5 h-3.5" />
              <span>{hasStrategy ? "Ver Meu Negócio" : "Configurar Negócio"}</span>
            </Link>
          </div>

          {decisions.length > 0 ? (
            <div className="space-y-2.5">
              {decisions.slice(0, 3).map((dec) => {
                const brandPct = dec.horizon_mix?.brand_building_pct;
                const actPct = dec.horizon_mix?.commercial_activation_pct;
                return (
                  <div
                    key={dec.id}
                    className="p-4 rounded-2xl bg-[var(--mz-subtle)]/75 border border-[var(--mz-rule-subtle)] hover:border-[var(--mz-gold)]/45 transition-all flex flex-col sm:flex-row sm:items-center justify-between gap-3"
                  >
                    <div className="min-w-0 space-y-1">
                      <div className="flex flex-wrap items-center gap-1.5">
                        {dec.evidence_ids?.slice(0, 2).map((ev) => (
                          <span
                            key={ev}
                            className="px-2 py-0.5 rounded-full bg-[var(--mz-gold-soft)] text-[var(--mz-gold-text)] font-mono text-[10px] font-bold"
                          >
                            {ev}
                          </span>
                        ))}
                        {typeof brandPct === "number" && typeof actPct === "number" && (
                          <span className="px-2 py-0.5 rounded-full bg-[var(--mz-elevated)] border border-[var(--mz-rule)] text-[10px] font-mono text-[var(--mz-muted)]">
                            {brandPct}/{actPct}
                          </span>
                        )}
                      </div>
                      <p className="font-abhaya text-lg font-bold text-[var(--mz-text)] leading-snug">
                        {dec.title}
                      </p>
                      <p className="text-xs text-[var(--mz-muted)] line-clamp-1">
                        {dec.rationale || dec.objective}
                      </p>
                    </div>
                    <Link
                      href={`/dashboard/conteudo?pauta=${encodeURIComponent(dec.title)}&decision_id=${dec.id}`}
                      className="shrink-0 mz-btn-secondary inline-flex items-center gap-1.5 px-3.5 py-2 text-xs font-bold text-[var(--mz-gold-text)]"
                    >
                      <span>Escrever com Olavo</span>
                      <ArrowRight className="w-3.5 h-3.5" />
                    </Link>
                  </div>
                );
              })}
            </div>
          ) : (
            <div className="space-y-3">
              <div className="flex flex-wrap gap-2">
                {pillars.map((pillar, i) => (
                  <Link
                    key={i}
                    href={`/dashboard/conteudo?pauta=${encodeURIComponent(`Conteúdo sobre ${pillar}`)}`}
                    className="mz-btn-secondary px-3 py-1.5 text-xs font-semibold inline-flex items-center gap-1.5"
                  >
                    <span className="w-1.5 h-1.5 rounded-full bg-[var(--mz-gold)]" />
                    {pillar}
                  </Link>
                ))}
              </div>
              <p className="text-xs text-[var(--mz-muted)] leading-relaxed">
                Nenhuma decisão formal cravada ainda. Clique em{" "}
                <button
                  type="button"
                  onClick={() => onToggleQuickForm(true)}
                  className="font-bold text-[var(--mz-gold-text)] hover:underline cursor-pointer"
                >
                  Nova Decisão
                </button>{" "}
                para ancorar sua próxima campanha em evidências ou escolha um pilar acima para escrever com o Olavo.
              </p>
            </div>
          )}
        </div>

        {/* SEÇÃO 2: FILA IMEDIATA DE PRODUÇÃO */}
        <div>
          <div className="flex items-center justify-between gap-2 mb-3">
            <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-muted)]">
              Fila Imediata de Produção ({pendingTasks.length})
            </span>
            <Link
              href="/dashboard/projetos"
              className="inline-flex items-center gap-1 text-xs font-semibold text-[var(--mz-gold-text)] hover:text-[var(--mz-text)]"
            >
              <KanbanSquare className="w-3.5 h-3.5" /> Ver Calendário
            </Link>
          </div>

          {pendingTasks.length === 0 ? (
            <div className="py-6 px-5 rounded-2xl bg-[var(--mz-subtle)] text-center">
              <p className="font-abhaya text-xl font-bold text-[var(--mz-text)]">
                Nenhuma pauta pendente na fila
              </p>
              <p className="text-xs text-[var(--mz-muted)] mt-1">
                Puxe uma oportunidade do Radar ao lado ou transforme uma decisão em roteiro no Estúdio.
              </p>
            </div>
          ) : (
            <div className="divide-y divide-[var(--mz-rule-subtle)] -mx-2">
              {pendingTasks.slice(0, 4).map((task, idx) => (
                <Link
                  key={task.id}
                  href={`/dashboard/conteudo?pauta=${encodeURIComponent(task.title)}`}
                  className="py-3 px-3 flex items-center justify-between gap-4 mz-row-hover group"
                >
                  <div className="flex items-center gap-3 min-w-0">
                    <span className="w-6 h-6 rounded-full bg-[var(--mz-subtle)] text-[var(--mz-gold-text)] font-abhaya font-bold text-sm flex items-center justify-center shrink-0">
                      {idx + 1}
                    </span>
                    <div className="min-w-0">
                      <p className="text-sm font-semibold text-[var(--mz-text)] group-hover:text-[var(--mz-gold-text)] truncate">
                        {task.title}
                      </p>
                      <div className="flex items-center gap-2 mt-0.5">
                        <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)]">
                          {task.pillar || "Conteúdo"}
                        </span>
                        {task.due_date && (
                          <span className="text-[11px] text-[var(--mz-muted)] flex items-center gap-1">
                            <Calendar className="w-3 h-3 text-[var(--mz-gold-text)]" />
                            {task.due_date}
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                  <span className="shrink-0 inline-flex items-center gap-1 text-xs font-bold text-[var(--mz-gold-text)]">
                    Criar <ArrowRight className="w-3.5 h-3.5" />
                  </span>
                </Link>
              ))}
            </div>
          )}
        </div>
      </div>
    </Panel>
  );
}
