"use client";

import React, { useState } from "react";
import { Bot, RotateCcw, Send, ShieldAlert, ShieldCheck, CheckCircle2 } from "lucide-react";
import type { ProductionDraftBlock, ProductionQueueItem } from "./types";

interface OlavoStudioPanelProps {
  apiUrl: string;
  tenantId: number | null;
  activeItem: ProductionQueueItem;
  editBlocks: ProductionDraftBlock[];
  editHook: string;
  editCaptionBody: string;
  editCta: string;
  divergenceWarnings: string[];
  overrideAcknowledged: boolean;
  onToggleOverrideAcknowledged: (val: boolean) => void;
  onApplyOlavoSuggestion: (payload: {
    blocks?: ProductionDraftBlock[];
    hook?: string;
    captionBody?: string;
    cta?: string;
  }) => void;
  onRestoreOriginalFormula: () => void;
  getAuthHeaders: () => Record<string, string>;
}

const QUICK_PROMPTS = [
  "Deixe o gancho mais incisivo sem clichês",
  "Encurte o roteiro para fala direta em 40s",
  "Reforce a prova com [E0xx] e CTA de Direct",
];

export default function OlavoStudioPanel({
  apiUrl,
  tenantId,
  activeItem,
  editBlocks,
  editHook,
  editCaptionBody,
  editCta,
  divergenceWarnings,
  overrideAcknowledged,
  onToggleOverrideAcknowledged,
  onApplyOlavoSuggestion,
  onRestoreOriginalFormula,
  getAuthHeaders,
}: OlavoStudioPanelProps) {
  const [instruction, setInstruction] = useState("");
  const [refining, setRefining] = useState(false);
  const [olavoNote, setOlavoNote] = useState<string | null>(null);
  const [showFormula, setShowFormula] = useState(false);

  const formula = activeItem.draft.olavo_formula_snapshot;
  const skeleton = formula?.debriefing_skeleton;

  const handleRefine = async (customPrompt?: string) => {
    const text = (customPrompt ?? instruction).trim();
    if (!text || !tenantId) return;
    setRefining(true);
    setOlavoNote(null);
    try {
      const res = await fetch(
        `${apiUrl}/api/copywriter/${tenantId}/studio-items/${activeItem.item_id}/refine`,
        {
          method: "POST",
          headers: getAuthHeaders(),
          body: JSON.stringify({
            instruction: text,
            current_blocks: editBlocks,
            current_hook: editHook,
            current_caption_body: editCaptionBody,
            current_cta: editCta,
          }),
        }
      );
      if (res.ok) {
        const data = await res.json();
        onApplyOlavoSuggestion({
          blocks: data.suggested_blocks,
          hook: data.suggested_hook,
          captionBody: data.suggested_caption_body,
          cta: data.suggested_cta,
        });
        setOlavoNote(data.olavo_note || "Ajuste calibrado pelo Olavo mantendo a fórmula original.");
        if (!customPrompt) setInstruction("");
      }
    } finally {
      setRefining(false);
    }
  };

  return (
    <div className="p-4 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-gold)]/45 space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <span className="w-7 h-7 rounded-lg bg-[#131E34] text-[#C7A86F] flex items-center justify-center">
            <Bot className="w-4 h-4" />
          </span>
          <div>
            <p className="text-xs font-extrabold text-[var(--mz-text)]">
              Olavo · Copywriter Sênior do Estúdio
            </p>
            <p className="text-[11px] text-[var(--mz-muted)]">
              Calibrado com Briefing do Negócio, Debriefing, Resultados Regressos e Memória de Voz
            </p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          {formula && (
            <>
              <button
                type="button"
                onClick={() => setShowFormula((v) => !v)}
                className="px-2.5 py-1 rounded-lg border border-[var(--mz-rule)] text-[11px] font-bold text-[var(--mz-text)] hover:bg-[var(--mz-subtle)] cursor-pointer"
              >
                {showFormula ? "Ocultar Fórmula" : "Ver Fórmula Original"}
              </button>
              <button
                type="button"
                onClick={onRestoreOriginalFormula}
                className="px-2.5 py-1 rounded-lg border border-[var(--mz-gold)]/50 text-[11px] font-bold text-[var(--mz-gold-text)] hover:bg-[var(--mz-gold)]/10 inline-flex items-center gap-1 cursor-pointer"
              >
                <RotateCcw className="w-3 h-3" />
                Restaurar Fórmula
              </button>
            </>
          )}
        </div>
      </div>

      {showFormula && formula && (
        <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-[11px] space-y-1.5">
          <div className="flex items-center gap-1.5 font-bold text-[var(--mz-text)]">
            <ShieldCheck className="w-3.5 h-3.5 text-emerald-700" />
            <span>Fórmula Imutável do Olavo (Snapshot Protegido)</span>
          </div>
          <p className="text-[var(--mz-muted)]">
            <strong>Esqueleto:</strong> {skeleton?.pillar_name} · {skeleton?.format?.toUpperCase()} ·{" "}
            {skeleton?.swipe_letter} · KPI: {skeleton?.target_kpi}
          </p>
          {formula.prisma_thesis && (
            <p className="text-[var(--mz-muted)]">
              <strong>Tese Estratégica:</strong> {formula.prisma_thesis}
            </p>
          )}
          {formula.cited_evidences && formula.cited_evidences.length > 0 && (
            <p className="text-[var(--mz-muted)]">
              <strong>Provas [E0xx]:</strong> {formula.cited_evidences.join(", ")}
            </p>
          )}
        </div>
      )}

      {divergenceWarnings.length > 0 && (
        <div className="p-3 rounded-xl bg-amber-500/10 border border-amber-600/40 space-y-2">
          <div className="flex items-start gap-2 text-xs font-bold text-amber-900">
            <ShieldAlert className="w-4 h-4 shrink-0 mt-0.5 text-amber-700" />
            <div>
              <p>Atenção: sua edição diverge da fórmula original do Olavo</p>
              <ul className="list-disc pl-4 mt-1 font-normal text-[11px] space-y-0.5">
                {divergenceWarnings.map((w, idx) => (
                  <li key={idx}>{w}</li>
                ))}
              </ul>
            </div>
          </div>
          <label className="flex items-center gap-2 text-[11px] font-bold text-amber-950 cursor-pointer">
            <input
              type="checkbox"
              checked={overrideAcknowledged}
              onChange={(e) => onToggleOverrideAcknowledged(e.target.checked)}
              className="rounded border-amber-700"
            />
            <span>
              Assumo a alteração fora da fórmula sob minha responsabilidade (salvar versão editada para o Olavo aprender)
            </span>
          </label>
        </div>
      )}

      {olavoNote && (
        <div className="px-3 py-2 rounded-xl bg-emerald-500/10 border border-emerald-600/30 text-[11px] text-emerald-900 flex items-center gap-1.5">
          <CheckCircle2 className="w-3.5 h-3.5 shrink-0" />
          <span>{olavoNote}</span>
        </div>
      )}

      <div className="flex flex-wrap gap-1.5">
        {QUICK_PROMPTS.map((q) => (
          <button
            key={q}
            type="button"
            disabled={refining || !tenantId}
            onClick={() => handleRefine(q)}
            className="px-2.5 py-1 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-[11px] font-semibold text-[var(--mz-text)] hover:border-[var(--mz-gold)] disabled:opacity-50 cursor-pointer"
          >
            {q}
          </button>
        ))}
      </div>

      <div className="flex items-center gap-2">
        <input
          type="text"
          value={instruction}
          onChange={(e) => setInstruction(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              handleRefine();
            }
          }}
          placeholder="Peça um ajuste ao Olavo nesta peça (ex.: troque o gancho para objeção de preço)..."
          className="flex-1 px-3 py-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
        />
        <button
          type="button"
          disabled={refining || !instruction.trim() || !tenantId}
          onClick={() => handleRefine()}
          className="mz-btn-primary px-3.5 py-2 text-xs font-bold inline-flex items-center gap-1.5 disabled:opacity-50 cursor-pointer"
        >
          <Send className="w-3.5 h-3.5" />
          <span>{refining ? "Calibrando..." : "Calibrar"}</span>
        </button>
      </div>
    </div>
  );
}
