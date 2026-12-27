"use client";

import React, { useEffect, useMemo, useState } from "react";
import {
  Layers,
  CheckCircle2,
  RotateCw,
  ChevronLeft,
  ChevronRight,
  PenTool,
  FileText,
  Palette,
  ClipboardCheck,
  Copy,
  Check,
  Download,
  BookOpen,
  Radar,
  Sliders,
} from "lucide-react";
import { useActiveClient } from "@/contexts/ActiveClientContext";
import OlavoStudioPanel from "./OlavoStudioPanel";
import {
  PieceFormat,
  ProductionDraftBlock,
  ProductionQueueItem,
  ProductionWeekSummary,
  STATUS_LABELS,
} from "./types";

interface BatchProductionViewProps {
  planId: number | null;
  initialFocusItemId: number | null;
  apiUrl: string;
  getAuthHeaders: () => Record<string, string>;
  swipeHighlights: Array<{ id: string; db_id?: number; study_number?: number; title: string; author: string }>;
  onExportPiecePdf: (item: ProductionQueueItem, blocks: ProductionDraftBlock[], captionHook: string, captionBody: string, captionCta: string) => Promise<void>;
  onOpenWizardIfEmpty: () => void;
  onItemStatusChanged?: (itemId: number, newStatus: string, newTitle: string) => void;
}

type WorkbenchSubTab = "script" | "caption" | "art" | "review";

const LIFECYCLE_STEPS = [
  { status: "planned", label: "Ideia" },
  { status: "drafting", label: "Em Produção" },
  { status: "in_review", label: "Em Revisão" },
  { status: "approved", label: "Aprovado" },
  { status: "scheduled", label: "Agendado" },
  { status: "ready_monitoring", label: "À Espreita (Radar)" },
  { status: "published", label: "Publicado" },
];

const FORMAT_CHOICES: Array<{ slug: string; label: PieceFormat; tplId: string }> = [
  { slug: "reels", label: "Reels", tplId: "carta_01_bifurcacao" },
  { slug: "carrossel", label: "Carrossel", tplId: "carta_14_autopsia" },
  { slug: "anuncio_meta", label: "Anúncio", tplId: "carta_anuncio_10_etapas" },
  { slug: "carta_vendas", label: "Carta de Vendas", tplId: "carta_vendas_cliente" },
  { slug: "post_estatico", label: "Post Estático", tplId: "carta_64_post_tese" },
  { slug: "stories", label: "Stories", tplId: "carta_51_stories_diagnostico" },
];

export default function BatchProductionView({
  planId,
  initialFocusItemId,
  apiUrl,
  getAuthHeaders,
  swipeHighlights,
  onExportPiecePdf,
  onOpenWizardIfEmpty,
  onItemStatusChanged,
}: BatchProductionViewProps) {
  const [loadingQueue, setLoadingQueue] = useState(false);
  const [weeks, setWeeks] = useState<ProductionWeekSummary[]>([]);
  const [selectedWeekMonday, setSelectedWeekMonday] = useState<string>("");
  const [queueItems, setQueueItems] = useState<ProductionQueueItem[]>([]);
  const [activeIndex, setActiveIndex] = useState<number>(0);
  const [subTab, setSubTab] = useState<WorkbenchSubTab>("script");

  // Estados de Edição Local do Item Ativo
  const [editTitle, setEditTitle] = useState("");
  const [editFormatSlug, setEditFormatSlug] = useState("reels");
  const [editBlocks, setEditBlocks] = useState<ProductionDraftBlock[]>([]);
  const [editCaptionHook, setEditCaptionHook] = useState("");
  const [editCaptionBody, setEditCaptionBody] = useState("");
  const [editCaptionCta, setEditCaptionCta] = useState("");
  const [editVisualDirection, setEditVisualDirection] = useState("");
  const [editReviewNotes, setEditReviewNotes] = useState("");
  const [checkedArtItems, setCheckedArtItems] = useState<Record<number, boolean>>({});
  const [selectedSwipeOverride, setSelectedSwipeOverride] = useState<string>("");

  // Estados de Operação em Lote / Salvamento
  const [batchGenerating, setBatchGenerating] = useState(false);
  const [savingDraft, setSavingDraft] = useState(false);
  const [batchAdvancing, setBatchAdvancing] = useState(false);
  const [copiedPiece, setCopiedPiece] = useState(false);
  const [feedbackToast, setFeedbackToast] = useState<string | null>(null);
  const [divergenceWarnings, setDivergenceWarnings] = useState<string[]>([]);
  const [overrideAcknowledged, setOverrideAcknowledged] = useState(false);
  const { activeTenantId } = useActiveClient();

  const hydrateEditorFromItem = (item: ProductionQueueItem | undefined) => {
    if (!item) return;
    setEditTitle(item.title);
    setEditFormatSlug(item.format || "reels");
    setEditBlocks(item.draft.blocks || []);
    setEditCaptionHook(item.draft.caption_hook || "");
    setEditCaptionBody(item.draft.caption_body || "");
    setEditCaptionCta(item.draft.caption_cta || "");
    setEditVisualDirection(item.draft.visual_direction || item.draft.art_brief?.summary || "");
    setEditReviewNotes(item.draft.review_notes || "");
    setDivergenceWarnings(item.draft.formula_divergence_warnings || []);
    setOverrideAcknowledged(Boolean(item.draft.formula_override_acknowledged));
    setCheckedArtItems({});
    setSelectedSwipeOverride(
      item.swipe_library_item_id ? `db-${item.swipe_library_item_id}` : swipeHighlights[0]?.id || ""
    );
  };

  const fetchQueue = async (targetWeek?: string, focusItemId?: number | null) => {
    if (!planId) return;
    setLoadingQueue(true);
    try {
      const q = targetWeek ? `?week_monday=${encodeURIComponent(targetWeek)}` : "";
      const res = await fetch(`${apiUrl}/api/studio/production/plans/${planId}/queue${q}`, {
        headers: getAuthHeaders(),
      });
      if (!res.ok) return;
      const data = await res.json();
      const loadedWeeks: ProductionWeekSummary[] = data.weeks || [];
      setWeeks(loadedWeeks);

      // Na primeira carga sem semana filtrada, foca automaticamente na semana do `focusItemId` ou na Semana 1
      if (!targetWeek && loadedWeeks.length > 0) {
        const allItems: ProductionQueueItem[] = data.queue || [];
        let chosenMon = loadedWeeks[0].week_monday;
        if (focusItemId) {
          const found = allItems.find((i) => i.item_id === focusItemId);
          if (found) chosenMon = found.week_monday;
        }
        setSelectedWeekMonday(chosenMon);
        const filtered = allItems.filter((i) => i.week_monday === chosenMon);
        setQueueItems(filtered);
        const idx = focusItemId ? Math.max(0, filtered.findIndex((i) => i.item_id === focusItemId)) : 0;
        setActiveIndex(idx);
        hydrateEditorFromItem(filtered[idx]);
      } else {
        const items: ProductionQueueItem[] = data.queue || [];
        setQueueItems(items);
        const idx = focusItemId ? Math.max(0, items.findIndex((i) => i.item_id === focusItemId)) : 0;
        setActiveIndex(idx);
        hydrateEditorFromItem(items[idx]);
      }
    } finally {
      setLoadingQueue(false);
    }
  };

  useEffect(() => {
    if (planId) {
      fetchQueue(undefined, initialFocusItemId);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [planId, initialFocusItemId]);

  const activeItem = queueItems[activeIndex];
  const currentWeekSummary = useMemo(
    () => weeks.find((w) => w.week_monday === selectedWeekMonday) || null,
    [weeks, selectedWeekMonday]
  );

  const handleSelectWeek = async (weekMon: string) => {
    setSelectedWeekMonday(weekMon);
    await fetchQueue(weekMon, null);
  };

  const handleSelectQueueIndex = (idx: number) => {
    if (idx < 0 || idx >= queueItems.length) return;
    setActiveIndex(idx);
    hydrateEditorFromItem(queueItems[idx]);
  };

  // Gera em lote todas as peças da semana selecionada (5 a 7 peças de uma só vez!)
  const handleGenerateWeekBatch = async (regenerate = false) => {
    if (!planId || !selectedWeekMonday) return;
    setBatchGenerating(true);
    setFeedbackToast(null);
    try {
      const res = await fetch(`${apiUrl}/api/studio/production/plans/${planId}/batch-generate`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({
          week_monday: selectedWeekMonday,
          regenerate,
        }),
      });
      if (res.ok) {
        const data = await res.json();
        setWeeks(data.weeks || []);
        const updatedQueue: ProductionQueueItem[] = data.queue || [];
        setQueueItems(updatedQueue);
        const safeIdx = Math.min(activeIndex, Math.max(0, updatedQueue.length - 1));
        setActiveIndex(safeIdx);
        hydrateEditorFromItem(updatedQueue[safeIdx]);
        setFeedbackToast(
          `Lote semanal confeccionado: ${data.crafted_count} peças geradas com Roteiro, Legenda e Direção de Arte!`
        );
      }
    } finally {
      setBatchGenerating(false);
    }
  };

  // Remolda a peça ativa ao trocar a Carta do Swipe File ou o Formato
  const handleApplySwipeToActiveItem = async (nextFmtSlug: string, swipeId: string) => {
    if (!activeItem) return;
    const fmtChoice = FORMAT_CHOICES.find((f) => f.slug === nextFmtSlug) || FORMAT_CHOICES[0];
    setSavingDraft(true);
    try {
      const res = await fetch(`${apiUrl}/api/content/apply-template`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({
          title: editTitle,
          format: fmtChoice.label,
          pillar: activeItem.pillar_name,
          content_template_id: fmtChoice.tplId,
          caption_template_id:
            activeItem.role_family === "activation" ? "legenda_06_conversao" : "legenda_01_contraste",
          swipe_letter_id: swipeId || null,
        }),
      });
      if (res.ok) {
        const data = await res.json();
        if (data.content?.blocks) setEditBlocks(data.content.blocks);
        if (data.caption) {
          setEditCaptionHook(data.caption.hook_line || "");
          setEditCaptionBody(data.caption.body || "");
          setEditCaptionCta(data.caption.cta_line || "");
        }
      }
    } finally {
      setSavingDraft(false);
    }
  };

  // Salva o item atual e opcionalmente avança o status + pula para a próxima peça da fila!
  const handleSaveCurrentItem = async (opts?: {
    targetStatus?: string;
    advanceToNext?: boolean;
  }) => {
    if (!activeItem) return;
    setSavingDraft(true);
    setFeedbackToast(null);
    try {
      const res = await fetch(`${apiUrl}/api/studio/production/items/${activeItem.item_id}/draft`, {
        method: "PATCH",
        headers: getAuthHeaders(),
        body: JSON.stringify({
          title: editTitle,
          format_slug: editFormatSlug,
          blocks: editBlocks,
          caption_hook: editCaptionHook,
          caption_body: editCaptionBody,
          caption_cta: editCaptionCta,
          visual_direction: editVisualDirection,
          review_notes: editReviewNotes,
          target_status: opts?.targetStatus || undefined,
          acknowledge_formula_override: overrideAcknowledged,
        }),
      });
      if (res.ok) {
        const data = await res.json();
        const updatedItem: ProductionQueueItem = data.item;
        const nextList = queueItems.map((it, i) => (i === activeIndex ? updatedItem : it));
        setQueueItems(nextList);

        // Atualiza contadores semanais
        setWeeks((prev) =>
          prev.map((w) => {
            if (w.week_monday !== selectedWeekMonday) return w;
            const drafted = nextList.filter((x) => x.stage_progress.script_ready).length;
            const approved = nextList.filter((x) => x.stage_progress.review_approved).length;
            return { ...w, drafted_count: drafted, approved_or_ready_count: approved };
          })
        );

        if (onItemStatusChanged) {
          onItemStatusChanged(updatedItem.item_id, updatedItem.status, updatedItem.title);
        }

        if (opts?.advanceToNext && activeIndex < nextList.length - 1) {
          const nextIdx = activeIndex + 1;
          setActiveIndex(nextIdx);
          hydrateEditorFromItem(nextList[nextIdx]);
          setFeedbackToast(
            `Peça #${activeIndex + 1} salva (${STATUS_LABELS[updatedItem.status]?.label || updatedItem.status}). Avançando para Peça #${nextIdx + 1}!`
          );
        } else {
          hydrateEditorFromItem(updatedItem);
          setFeedbackToast(
            `Peça salva com sucesso (${STATUS_LABELS[updatedItem.status]?.label || updatedItem.status}).`
          );
        }
      }
    } finally {
      setSavingDraft(false);
    }
  };

  // Transição em lote para a semana inteira
  const handleBatchWeekStatus = async (targetStatus: string) => {
    if (!planId || queueItems.length === 0) return;
    setBatchAdvancing(true);
    setFeedbackToast(null);
    try {
      const res = await fetch(`${apiUrl}/api/studio/production/plans/${planId}/batch-status`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({
          item_ids: queueItems.map((q) => q.item_id),
          target_status: targetStatus,
        }),
      });
      if (res.ok) {
        await fetchQueue(selectedWeekMonday, activeItem?.item_id);
        setFeedbackToast(
          `Semana atualizada em lote para '${STATUS_LABELS[targetStatus]?.label || targetStatus}'!`
        );
      }
    } finally {
      setBatchAdvancing(false);
    }
  };

  const handleCopyCurrentPiece = () => {
    const scriptText = editBlocks
      .map((b, i) => `[${i + 1}. ${b.tag}]\n${b.content.trim()}`)
      .join("\n\n");
    const capText = [editCaptionHook.trim(), editCaptionBody.trim(), editCaptionCta.trim()]
      .filter(Boolean)
      .join("\n\n");
    navigator.clipboard.writeText(
      `PEÇA: ${editTitle}\n\n=== ROTEIRO ===\n${scriptText}\n\n=== LEGENDA ===\n${capText}\n\n=== DIREÇÃO DE ARTE ===\n${editVisualDirection}`
    );
    setCopiedPiece(true);
    setTimeout(() => setCopiedPiece(false), 2200);
  };

  if (!planId) {
    return (
      <div className="p-10 rounded-3xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-center space-y-4">
        <Layers className="w-8 h-8 text-[var(--mz-gold-text)] mx-auto" />
        <h3 className="font-abhaya text-3xl font-bold text-[var(--mz-text)]">
          Crie seu Plano antes de iniciar a Produção em Lote
        </h3>
        <p className="text-xs sm:text-sm text-[var(--mz-muted)] max-w-lg mx-auto">
          Assim que o calendário imediato for gerado, todas as semanas aparecerão aqui prontas para confecção em lote.
        </p>
        <button
          type="button"
          onClick={onOpenWizardIfEmpty}
          className="mz-btn-primary px-6 py-3 text-xs font-bold cursor-pointer"
        >
          Abrir Assistente de Plano (5 Passos)
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-5">
      {/* =====================================================================
          1. BARRA CONTROLADORA DO LOTE SEMANAL
          ===================================================================== */}
      <div className="p-5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-gold)]/45 space-y-4">
        <div className="flex flex-col xl:flex-row xl:items-center justify-between gap-4">
          <div className="space-y-1">
            <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
              ESTEIRA DE PRODUÇÃO EM LOTE · SELECIONE A SEMANA E CONFECCIONE EM SEQUÊNCIA
            </span>
            <h2 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)]">
              Fila Semanal sem Sair da Tela
            </h2>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              disabled={batchGenerating || loadingQueue}
              onClick={() => handleGenerateWeekBatch(false)}
              className="mz-btn-primary px-4 py-2.5 text-xs font-bold inline-flex items-center gap-2 cursor-pointer disabled:opacity-50 shadow-sm"
            >
              {batchGenerating ? (
                <>
                  <RotateCw className="w-3.5 h-3.5 animate-spin" />
                  <span>Gerando Lote Semanal...</span>
                </>
              ) : (
                <>
                  <Layers className="w-3.5 h-3.5" />
                  <span>Gerar Lote da Semana ({queueItems.length} peças)</span>
                </>
              )}
            </button>

            <button
              type="button"
              disabled={batchAdvancing || queueItems.length === 0}
              onClick={() => handleBatchWeekStatus("approved")}
              className="mz-btn-secondary px-3.5 py-2.5 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer disabled:opacity-50"
            >
              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-700" />
              <span>Aprovar Semana</span>
            </button>

            <button
              type="button"
              disabled={batchAdvancing || queueItems.length === 0}
              onClick={() => handleBatchWeekStatus("ready_monitoring")}
              className="mz-btn-secondary px-3.5 py-2.5 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer disabled:opacity-50"
            >
              <Radar className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
              <span>Monitorar Semana no Radar</span>
            </button>
          </div>
        </div>

        {/* Seletor de Semanas com Progresso */}
        <div className="flex flex-wrap items-center gap-2 pt-2 border-t border-[var(--mz-rule)]">
          {weeks.map((wk) => {
            const selected = wk.week_monday === selectedWeekMonday;
            return (
              <button
                key={wk.week_monday}
                type="button"
                onClick={() => handleSelectWeek(wk.week_monday)}
                className={`px-3.5 py-2 rounded-xl border text-left transition-all cursor-pointer ${
                  selected
                    ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] border-[var(--mz-action-bg)]"
                    : "bg-[var(--mz-subtle)] text-[var(--mz-text)] border-[var(--mz-rule)] hover:border-[var(--mz-gold)]"
                }`}
              >
                <span className="text-xs font-bold block">{wk.label}</span>
                <span className="font-mono text-[9.5px] opacity-80 block">
                  Rascunhos: {wk.drafted_count}/{wk.total_items} · Aprovadas: {wk.approved_or_ready_count}/{wk.total_items}
                </span>
              </button>
            );
          })}
        </div>

        {feedbackToast && (
          <div className="p-3 rounded-xl bg-emerald-600/12 border border-emerald-600/35 text-xs font-semibold text-emerald-900 flex items-center justify-between">
            <span>{feedbackToast}</span>
            <button
              type="button"
              onClick={() => setFeedbackToast(null)}
              className="font-mono text-[10px] underline cursor-pointer"
            >
              Fechar
            </button>
          </div>
        )}
      </div>

      {/* =====================================================================
          2. FILA LATERAL SEQUENCIAL + BANCADA ESTRUTURADA EM 4 FRENTES
          ===================================================================== */}
      {loadingQueue ? (
        <div className="py-16 text-center text-xs text-[var(--mz-muted)] flex flex-col items-center gap-2">
          <RotateCw className="w-6 h-6 text-[var(--mz-gold)] animate-spin" />
          <span>Carregando lote da semana...</span>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
          {/* COLUNA ESQUERDA: FILA DA SEMANA */}
          <aside className="lg:col-span-4 2xl:col-span-3 space-y-2.5 lg:sticky lg:top-20">
            <div className="p-4 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-3">
              <div className="flex items-center justify-between">
                <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)]">
                  {currentWeekSummary?.label || "Fila da Semana"}
                </span>
                <span className="font-mono text-[10px] font-bold text-[var(--mz-muted)]">
                  {activeIndex + 1} / {queueItems.length}
                </span>
              </div>

              <div className="space-y-2 max-h-[70vh] overflow-y-auto custom-scrollbar pr-1">
                {queueItems.map((qItem, idx) => {
                  const isCurrent = idx === activeIndex;
                  const stMeta = STATUS_LABELS[qItem.status] || STATUS_LABELS.planned;
                  const prog = qItem.stage_progress;
                  return (
                    <button
                      key={qItem.item_id}
                      type="button"
                      onClick={() => handleSelectQueueIndex(idx)}
                      className={`w-full text-left p-3.5 rounded-xl border transition-all cursor-pointer space-y-2 ${
                        isCurrent
                          ? "bg-[var(--mz-subtle)] border-[var(--mz-gold)] shadow-sm"
                          : "bg-[var(--mz-surface)] hover:bg-[var(--mz-subtle)]/50 border-[var(--mz-rule)]"
                      }`}
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="font-mono text-[10px] font-bold text-[var(--mz-gold-text)]">
                          0{idx + 1} · {qItem.scheduled_date.slice(8, 10)}/{qItem.scheduled_date.slice(5, 7)} · {qItem.display_format}
                        </span>
                        <span className={`px-2 py-0.5 rounded-full font-mono text-[8.5px] font-bold ${stMeta.badgeClass}`}>
                          {stMeta.label}
                        </span>
                      </div>

                      <p className="text-xs font-bold text-[var(--mz-text)] line-clamp-2 leading-snug">
                        {qItem.title}
                      </p>

                      {/* 4 Indicadores de Progresso do Item */}
                      <div className="grid grid-cols-4 gap-1 pt-1 font-mono text-[8.5px] uppercase">
                        <span className={prog.script_ready ? "text-emerald-700 font-bold" : "text-[var(--mz-muted)]"}>
                          {prog.script_ready ? "✓" : "○"} Roteiro
                        </span>
                        <span className={prog.caption_ready ? "text-emerald-700 font-bold" : "text-[var(--mz-muted)]"}>
                          {prog.caption_ready ? "✓" : "○"} Legenda
                        </span>
                        <span className={prog.art_ready ? "text-emerald-700 font-bold" : "text-[var(--mz-muted)]"}>
                          {prog.art_ready ? "✓" : "○"} Arte
                        </span>
                        <span className={prog.review_approved ? "text-emerald-700 font-bold" : "text-[var(--mz-muted)]"}>
                          {prog.review_approved ? "✓" : "○"} Revisão
                        </span>
                      </div>
                    </button>
                  );
                })}
              </div>
            </div>
          </aside>

          {/* COLUNA DIREITA: BANCADA SEQUENCIAL DO ITEM ATIVO */}
          {activeItem && (
            <div className="lg:col-span-8 2xl:col-span-9 space-y-5">
              {/* CABEÇALHO SEQUENCIAL + MÁQUINA DE ESTADOS */}
              <div className="p-5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-[var(--mz-rule)]">
                  <div className="flex items-center gap-2">
                    <button
                      type="button"
                      disabled={activeIndex === 0}
                      onClick={() => handleSelectQueueIndex(activeIndex - 1)}
                      className="p-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] disabled:opacity-35 cursor-pointer"
                    >
                      <ChevronLeft className="w-4 h-4 text-[var(--mz-text)]" />
                    </button>
                    <div>
                      <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] block">
                        PEÇA {activeIndex + 1} DE {queueItems.length} NA SEMANA · {activeItem.scheduled_date}
                        {activeItem.tracking_code ? ` · RASTREIO ${activeItem.tracking_code}` : ""}
                      </span>
                      <span className="text-xs text-[var(--mz-muted)]">
                        Swipe File: <strong className="text-[var(--mz-text)]">{activeItem.swipe_study_label || "Acervo Marco Zero"}</strong>
                        {activeItem.cep_trigger ? ` · CEP: "${activeItem.cep_trigger}"` : ""}
                      </span>
                    </div>
                  </div>

                  <div className="flex items-center gap-2">
                    <button
                      type="button"
                      disabled={savingDraft}
                      onClick={() => handleSaveCurrentItem({ advanceToNext: false })}
                      className="mz-btn-secondary px-3.5 py-2 text-xs font-bold cursor-pointer disabled:opacity-50"
                    >
                      {savingDraft ? "Salvando..." : "Salvar Rascunho"}
                    </button>
                    <button
                      type="button"
                      disabled={savingDraft}
                      onClick={() =>
                        handleSaveCurrentItem({
                          targetStatus: "approved",
                          advanceToNext: true,
                        })
                      }
                      className="mz-btn-primary px-4 py-2 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer disabled:opacity-50"
                    >
                      <CheckCircle2 className="w-3.5 h-3.5" />
                      <span>
                        {activeIndex < queueItems.length - 1
                          ? "Aprovar & Próxima da Fila →"
                          : "Aprovar Última da Semana"}
                      </span>
                    </button>
                  </div>
                </div>

                {/* Título + Seletor de Estado do Ciclo de Vida */}
                <div className="grid grid-cols-1 xl:grid-cols-12 gap-3 items-center">
                  <div className="xl:col-span-6">
                    <input
                      type="text"
                      value={editTitle}
                      onChange={(e) => setEditTitle(e.target.value)}
                      className="w-full px-3.5 py-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-sm font-bold text-[var(--mz-text)]"
                    />
                  </div>
                  <div className="xl:col-span-6 flex flex-wrap items-center gap-1">
                    {LIFECYCLE_STEPS.map((st) => {
                      const isCurr = activeItem.status === st.status;
                      return (
                        <button
                          key={st.status}
                          type="button"
                          onClick={() => handleSaveCurrentItem({ targetStatus: st.status })}
                          className={`px-2.5 py-1.5 rounded-lg font-mono text-[9.5px] font-bold uppercase border cursor-pointer ${
                            isCurr
                              ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] border-[var(--mz-action-bg)]"
                              : "bg-[var(--mz-subtle)] text-[var(--mz-muted)] hover:text-[var(--mz-text)] border-[var(--mz-rule)]"
                          }`}
                        >
                          {st.label}
                        </button>
                      );
                    })}
                  </div>
                </div>

                {/* Abas Internas das 4 Frentes de Produção */}
                <div className="flex flex-wrap items-center justify-between gap-3 pt-2 border-t border-[var(--mz-rule)]">
                  <div className="flex flex-wrap items-center gap-1.5">
                    {(
                      [
                        { id: "script", label: `01 · Roteiro (${editBlocks.length} blocos)`, icon: PenTool },
                        { id: "caption", label: "02 · Legenda & CTA", icon: FileText },
                        { id: "art", label: "03 · Direção de Arte", icon: Palette },
                        { id: "review", label: "04 · Revisão & Exportar", icon: ClipboardCheck },
                      ] as Array<{ id: WorkbenchSubTab; label: string; icon: React.ComponentType<{ className?: string }> }>
                    ).map((tb) => {
                      const Icon = tb.icon;
                      const active = subTab === tb.id;
                      return (
                        <button
                          key={tb.id}
                          type="button"
                          onClick={() => setSubTab(tb.id)}
                          className={`px-3.5 py-2 rounded-xl text-xs font-bold inline-flex items-center gap-1.5 border cursor-pointer ${
                            active
                              ? "bg-[var(--mz-gold)]/20 text-[var(--mz-text)] border-[var(--mz-gold)]"
                              : "bg-[var(--mz-subtle)] text-[var(--mz-muted)] border-[var(--mz-rule)]"
                          }`}
                        >
                          <Icon className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                          <span>{tb.label}</span>
                        </button>
                      );
                    })}
                  </div>

                  {/* Troca Rápida de Formato ou Carta do Swipe File */}
                  <div className="flex items-center gap-2 flex-wrap">
                    <select
                      value={editFormatSlug}
                      onChange={(e) => {
                        const nextFmt = e.target.value;
                        setEditFormatSlug(nextFmt);
                        handleApplySwipeToActiveItem(nextFmt, selectedSwipeOverride);
                      }}
                      className="px-2.5 py-1.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs font-bold text-[var(--mz-text)] cursor-pointer"
                    >
                      {FORMAT_CHOICES.map((fc) => (
                        <option key={fc.slug} value={fc.slug}>
                          Formato: {fc.label}
                        </option>
                      ))}
                    </select>

                    {swipeHighlights.length > 0 && (
                      <div className="flex items-center gap-1">
                        <BookOpen className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                        <select
                          value={selectedSwipeOverride}
                          onChange={(e) => {
                            const sw = e.target.value;
                            setSelectedSwipeOverride(sw);
                            handleApplySwipeToActiveItem(editFormatSlug, sw);
                          }}
                          className="px-2.5 py-1.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-gold)]/45 text-xs font-bold text-[var(--mz-text)] max-w-[240px] truncate cursor-pointer"
                        >
                          {swipeHighlights.map((sw) => (
                            <option key={sw.id} value={sw.id}>
                              {sw.study_number ? `#${sw.study_number} · ` : ""}
                              {sw.title}
                            </option>
                          ))}
                        </select>
                      </div>
                    )}
                  </div>
                </div>
              </div>

              {/* ASSISTENTE EMBUTIDO DO OLAVO (COPYWRITER SÊNIOR DA PEÇA) */}
              <OlavoStudioPanel
                apiUrl={apiUrl}
                tenantId={activeTenantId}
                activeItem={activeItem}
                editBlocks={editBlocks}
                editHook={editCaptionHook}
                editCaptionBody={editCaptionBody}
                editCta={editCaptionCta}
                divergenceWarnings={divergenceWarnings}
                overrideAcknowledged={overrideAcknowledged}
                onToggleOverrideAcknowledged={setOverrideAcknowledged}
                onApplyOlavoSuggestion={({ blocks, hook, captionBody, cta }) => {
                  if (blocks) setEditBlocks(blocks);
                  if (hook !== undefined) setEditCaptionHook(hook);
                  if (captionBody !== undefined) setEditCaptionBody(captionBody);
                  if (cta !== undefined) setEditCaptionCta(cta);
                }}
                onRestoreOriginalFormula={() => {
                  const snap = activeItem.draft.olavo_formula_snapshot;
                  if (!snap) return;
                  if (snap.original_blocks) setEditBlocks(snap.original_blocks);
                  if (snap.original_hook !== undefined) setEditCaptionHook(snap.original_hook);
                  if (snap.original_caption_body !== undefined) setEditCaptionBody(snap.original_caption_body);
                  if (snap.original_cta !== undefined) setEditCaptionCta(snap.original_cta);
                  setDivergenceWarnings([]);
                  setOverrideAcknowledged(false);
                }}
                getAuthHeaders={getAuthHeaders}
              />

              {/* FRENTE 01: ROTEIRO EM BLOCOS (MÓDULO 3) */}
              {subTab === "script" && (
                <div className="p-6 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
                  {editBlocks.length === 0 ? (
                    <div className="py-10 text-center space-y-3">
                      <p className="text-xs text-[var(--mz-muted)]">
                        Esta peça ainda está em estado de pauta planejada. Clique abaixo para gerar os blocos a partir da carta do Swipe File (ou use &ldquo;Gerar Lote da Semana&rdquo; no topo).
                      </p>
                      <button
                        type="button"
                        onClick={() => handleApplySwipeToActiveItem(editFormatSlug, selectedSwipeOverride)}
                        className="mz-btn-primary px-5 py-2.5 text-xs font-bold cursor-pointer"
                      >
                        Gerar Blocos desta Peça Agora
                      </button>
                    </div>
                  ) : (
                    editBlocks.map((block, bIdx) => {
                      const isIdentity = block.role === "identity_50";
                      return (
                        <div
                          key={block.id || bIdx}
                          className={`p-4 rounded-2xl border space-y-2.5 ${
                            isIdentity
                              ? "bg-[var(--mz-gold)]/8 border-[var(--mz-gold)]/50"
                              : "bg-[var(--mz-subtle)] border-[var(--mz-rule)]"
                          }`}
                        >
                          <div className="flex items-center justify-between">
                            <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-text)]">
                              0{bIdx + 1} · {block.tag}
                            </span>
                            <span className="font-mono text-[9px] font-bold uppercase text-[var(--mz-gold-text)]">
                              {isIdentity ? "Moldagem Editorial" : "Estrutura Swipe File"}
                            </span>
                          </div>
                          <textarea
                            rows={isIdentity ? 4 : 3}
                            value={block.content}
                            onChange={(e) => {
                              const val = e.target.value;
                              setEditBlocks((prev) =>
                                prev.map((b, i) => (i === bIdx ? { ...b, content: val } : b))
                              );
                            }}
                            className="w-full p-3 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-xs sm:text-sm text-[var(--mz-text)] font-medium leading-relaxed resize-y"
                          />
                          {block.markers && block.markers.length > 0 && (
                            <details className="text-xs">
                              <summary className="font-mono text-[9.5px] font-bold uppercase text-[var(--mz-muted)] cursor-pointer inline-flex items-center gap-1">
                                <Sliders className="w-3 h-3 text-[var(--mz-gold-text)]" /> Inserir elementos do negócio ({block.markers.length})
                              </summary>
                              <div className="flex flex-wrap gap-1.5 mt-2">
                                {block.markers.map((m, mIdx) => (
                                  <button
                                    key={mIdx}
                                    type="button"
                                    onClick={() =>
                                      setEditBlocks((prev) =>
                                        prev.map((b, i) =>
                                          i === bIdx
                                            ? {
                                                ...b,
                                                content: /\[[^\]]+\]/.test(b.content)
                                                  ? b.content.replace(/\[[^\]]+\]/, m.suggestion)
                                                  : `${b.content.trim()} ${m.suggestion}`.trim(),
                                              }
                                            : b
                                        )
                                      )
                                    }
                                    className="px-2 py-1 rounded-lg bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-[11px] text-[var(--mz-text)] cursor-pointer truncate max-w-[260px]"
                                  >
                                    <strong className="text-[var(--mz-gold-text)]">{m.pillar}:</strong> {m.suggestion}
                                  </button>
                                ))}
                              </div>
                            </details>
                          )}
                        </div>
                      );
                    })
                  )}
                </div>
              )}

              {/* FRENTE 02: LEGENDA OFICIAL & 1ª LINHA RASTREADA */}
              {subTab === "caption" && (
                <div className="p-6 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
                  <div className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-gold)]/45 space-y-1.5">
                    <label className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)] flex items-center gap-1.5">
                      <Radar className="w-3.5 h-3.5" /> 1ª Linha da Legenda (Rastreada pelo Radar à Espreita)
                    </label>
                    <input
                      type="text"
                      value={editCaptionHook}
                      onChange={(e) => setEditCaptionHook(e.target.value)}
                      className="w-full px-3.5 py-2.5 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-xs sm:text-sm font-bold text-[var(--mz-text)]"
                    />
                  </div>

                  <div>
                    <label className="block font-mono text-[10px] font-bold uppercase text-[var(--mz-muted)] mb-1">
                      Corpo da Legenda
                    </label>
                    <textarea
                      rows={8}
                      value={editCaptionBody}
                      onChange={(e) => setEditCaptionBody(e.target.value)}
                      className="w-full p-3.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs sm:text-sm text-[var(--mz-text)] leading-relaxed resize-y"
                    />
                  </div>

                  <div>
                    <label className="block font-mono text-[10px] font-bold uppercase text-[var(--mz-muted)] mb-1">
                      Chamada para Ação (CTA)
                    </label>
                    <input
                      type="text"
                      value={editCaptionCta}
                      onChange={(e) => setEditCaptionCta(e.target.value)}
                      className="w-full px-3.5 py-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs sm:text-sm font-semibold text-[var(--mz-text)]"
                    />
                  </div>
                </div>
              )}

              {/* FRENTE 03: DIREÇÃO DE ARTE & ATIVOS DISTINTIVOS */}
              {subTab === "art" && (
                <div className="p-6 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
                  <div className="flex items-center justify-between flex-wrap gap-3">
                    <div>
                      <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] block">
                        ATIVOS DISTINTIVOS DA MARCA (BYRON SHARP / ROMANIUK)
                      </span>
                      <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                        Briefing Visual &amp; Checklist de Arte ({activeItem.display_format})
                      </h3>
                    </div>

                    <div className="flex items-center gap-2">
                      {(activeItem.draft.art_brief?.palette || ["#261810", "#C7A96F", "#FAF8F4"]).map((hex, i) => (
                        <span
                          key={i}
                          className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)] font-mono text-[10px] font-bold"
                        >
                          <span
                            className="w-3 h-3 rounded-full border border-black/20"
                            style={{ backgroundColor: hex }}
                          />
                          {hex}
                        </span>
                      ))}
                    </div>
                  </div>

                  <div>
                    <label className="block font-mono text-[10px] font-bold uppercase text-[var(--mz-muted)] mb-1">
                      Direção de Arte Editável (para Designer ou Gravação)
                    </label>
                    <textarea
                      rows={4}
                      value={editVisualDirection}
                      onChange={(e) => setEditVisualDirection(e.target.value)}
                      className="w-full p-3.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs sm:text-sm text-[var(--mz-text)] leading-relaxed"
                    />
                  </div>

                  {(activeItem.draft.art_brief?.checklist || []).length > 0 && (
                    <div className="space-y-2">
                      <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)] block">
                        Checklist de Execução Visual:
                      </span>
                      {activeItem.draft.art_brief.checklist.map((chk, idx) => (
                        <label
                          key={idx}
                          className="flex items-center gap-2.5 p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] cursor-pointer"
                        >
                          <input
                            type="checkbox"
                            checked={Boolean(checkedArtItems[idx])}
                            onChange={(e) =>
                              setCheckedArtItems((prev) => ({ ...prev, [idx]: e.target.checked }))
                            }
                          />
                          <span>{chk}</span>
                        </label>
                      ))}
                    </div>
                  )}
                </div>
              )}

              {/* FRENTE 04: REVISÃO, OBSERVAÇÕES E EXPORTAÇÃO */}
              {subTab === "review" && (
                <div className="p-6 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-5">
                  {activeItem.strategic_rationale && (
                    <div className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-muted)] leading-relaxed">
                      <strong className="text-[var(--mz-text)] block mb-1">
                        Racional Estratégico desta Peça no Plano:
                      </strong>
                      {activeItem.strategic_rationale}
                    </div>
                  )}

                  <div>
                    <label className="block font-mono text-[10px] font-bold uppercase text-[var(--mz-muted)] mb-1">
                      Notas de Revisão / Orientação de Ajuste
                    </label>
                    <textarea
                      rows={3}
                      placeholder="Registre ajustes solicitados ou observações antes da publicação..."
                      value={editReviewNotes}
                      onChange={(e) => setEditReviewNotes(e.target.value)}
                      className="w-full p-3.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs sm:text-sm text-[var(--mz-text)]"
                    />
                  </div>

                  <div className="flex flex-wrap items-center justify-between gap-3 pt-3 border-t border-[var(--mz-rule)]">
                    <div className="flex flex-wrap items-center gap-2">
                      <button
                        type="button"
                        onClick={() =>
                          onExportPiecePdf(
                            activeItem,
                            editBlocks,
                            editCaptionHook,
                            editCaptionBody,
                            editCaptionCta
                          )
                        }
                        disabled={editBlocks.length === 0}
                        className="mz-btn-secondary px-4 py-2.5 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer disabled:opacity-50"
                      >
                        <Download className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                        <span>Exportar PDF desta Peça</span>
                      </button>

                      <button
                        type="button"
                        onClick={handleCopyCurrentPiece}
                        className="mz-btn-secondary px-4 py-2.5 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer"
                      >
                        {copiedPiece ? <Check className="w-3.5 h-3.5 text-emerald-600" /> : <Copy className="w-3.5 h-3.5" />}
                        <span>{copiedPiece ? "Peça Copiada!" : "Copiar Roteiro + Legenda + Arte"}</span>
                      </button>
                    </div>

                    <div className="flex flex-wrap items-center gap-2">
                      <button
                        type="button"
                        onClick={() => handleSaveCurrentItem({ targetStatus: "in_review", advanceToNext: false })}
                        className="mz-btn-secondary px-4 py-2.5 text-xs font-bold cursor-pointer"
                      >
                        Enviar p/ Revisão
                      </button>
                      <button
                        type="button"
                        onClick={() =>
                          handleSaveCurrentItem({ targetStatus: "ready_monitoring", advanceToNext: true })
                        }
                        className="mz-btn-primary px-5 py-2.5 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer"
                      >
                        <Radar className="w-3.5 h-3.5" />
                        <span>Pronto p/ Monitorar &amp; Próxima →</span>
                      </button>
                    </div>
                  </div>
                </div>
              )}

              {/* RODAPÉ RÁPIDO DE NAVEGAÇÃO ENTRE PEÇAS DA FILA */}
              <div className="flex items-center justify-between text-xs text-[var(--mz-muted)] px-1">
                <button
                  type="button"
                  disabled={activeIndex === 0}
                  onClick={() => handleSelectQueueIndex(activeIndex - 1)}
                  className="inline-flex items-center gap-1 font-bold hover:text-[var(--mz-text)] disabled:opacity-35 cursor-pointer"
                >
                  <ChevronLeft className="w-4 h-4" /> Peça Anterior da Semana
                </button>
                <button
                  type="button"
                  disabled={activeIndex >= queueItems.length - 1}
                  onClick={() => handleSelectQueueIndex(activeIndex + 1)}
                  className="inline-flex items-center gap-1 font-bold hover:text-[var(--mz-text)] disabled:opacity-35 cursor-pointer"
                >
                  Próxima Peça da Semana <ChevronRight className="w-4 h-4" />
                </button>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
